"""Discord application for managing configured host services."""

import json
import logging
from pathlib import Path
import re
import time

import aiohttp
import discord
from discord import app_commands

CONFIG = Path("/config")
COMMAND_NAME = "serverops"
RESTART_COOLDOWN = 300
SAFE_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
CONTAINER_NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*")

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("server-ops")


async def docker_request(method: str, endpoint: str, timeout: int) -> dict | None:
    connector = aiohttp.UnixConnector(path="/var/run/docker.sock")
    async with aiohttp.ClientSession(
        connector=connector, timeout=aiohttp.ClientTimeout(total=timeout), raise_for_status=True,
    ) as session:
        async with session.request(method, f"http://docker{endpoint}") as response:
            if method == "GET":
                return await response.json()
            return None


class Bot(discord.Client):
    def __init__(self, config: dict):
        intents = discord.Intents.none()
        intents.guilds = True
        intents.guild_messages = True
        super().__init__(intents=intents)
        self.guild = discord.Object(id=int(config["guild_id"]))
        self.channel_id = int(config["channel_id"])
        self.role_id = int(config["role_id"])
        if min(self.guild.id, self.channel_id, self.role_id) <= 0 or self.role_id == self.guild.id:
            raise ValueError("Set a guild, channel, and specific operator role.")
        self.targets = config["servers"]
        for key, route in self.targets.items():
            if not SAFE_ID.fullmatch(key) or not CONTAINER_NAME.fullmatch(route["container"]):
                raise ValueError("Each target needs a valid ID and Docker container name.")
            if not isinstance(route["label"], str) or not 1 <= len(route["label"]) <= 100:
                raise ValueError("Set a target label between 1 and 100 characters.")
        self.cooldowns = {}
        self.pending = set()
        self.tree = app_commands.CommandTree(self)
        self.menu_id = None
        server_ops = app_commands.Group(name=COMMAND_NAME, description="Check and manage host services")
        server_ops.add_command(self.health_command())
        server_ops.add_command(self.restart_command())
        self.tree.add_command(server_ops, guild=self.guild)

    def allowed(self, interaction: discord.Interaction) -> bool:
        return (
            interaction.guild_id == self.guild.id
            and interaction.channel_id == self.channel_id
            and isinstance(interaction.user, discord.Member)
            and any(role.id == self.role_id for role in interaction.user.roles)
        )

    async def choose_target(self, interaction: discord.Interaction, current: str):
        if not self.allowed(interaction):
            return []
        return [
            app_commands.Choice(name=route["label"], value=key)
            for key, route in self.targets.items()
            if current.casefold() in f"{route['label']} {key}".casefold()
        ][:25]

    def health_command(self):
        @app_commands.command(name="health", description="Check a service’s Docker container state")
        @app_commands.describe(target="Service to check")
        async def command(interaction: discord.Interaction, target: str):
            if not self.allowed(interaction):
                await interaction.response.send_message("You can’t check services here.", ephemeral=True)
                return
            route = self.targets.get(target)
            if route is None:
                await interaction.response.send_message("Choose a configured service.")
                return

            await interaction.response.defer(thinking=True)
            try:
                container = await docker_request("GET", f"/containers/{route['container']}/json", timeout=20)
                state = container["State"]["Status"]
                message = f"{route['label']} · container {state}."
            except aiohttp.ClientResponseError as error:
                if error.status == 404:
                    message = f"{route['label']} · container not found."
                else:
                    log.exception("Docker health check failed for %s", target)
                    message = f"{route['label']} · Docker could not check the container."
            except (aiohttp.ClientError, TimeoutError):
                log.exception("Docker health check failed for %s", target)
                message = f"{route['label']} · could not reach Docker."
            await interaction.edit_original_response(content=message, allowed_mentions=discord.AllowedMentions.none())

        command.autocomplete("target")(self.choose_target)
        return command

    def restart_command(self):
        @app_commands.command(name="restart", description="Restart a service")
        @app_commands.describe(target="Service to restart")
        async def command(interaction: discord.Interaction, target: str):
            if not self.allowed(interaction):
                await interaction.response.send_message("You can’t restart services here.", ephemeral=True)
                return
            route = self.targets.get(target)
            if route is None:
                await interaction.response.send_message("Choose a configured service.")
                return

            if target in self.pending or time.monotonic() < self.cooldowns.get(target, 0):
                await interaction.response.send_message("That service was restarted recently or is restarting.")
                return

            self.pending.add(target)
            try:
                await interaction.response.defer(thinking=True)
                self.cooldowns[target] = time.monotonic() + RESTART_COOLDOWN
                log.info("Restart requested for %s by Discord user %s", target, interaction.user.id)
                await docker_request("POST", f"/containers/{route['container']}/restart", timeout=400)
                message = f"{route['label']} restarted. It may take a moment to become ready."
            except (aiohttp.ClientError, TimeoutError):
                log.exception("Restart failed for %s", target)
                message = f"Could not confirm the restart for {route['label']}."
            finally:
                self.pending.discard(target)
            await interaction.edit_original_response(content=message, allowed_mentions=discord.AllowedMentions.none())

        command.autocomplete("target")(self.choose_target)
        return command

    async def on_message(self, message: discord.Message):
        if (
            self.user is None
            or self.menu_id is None
            or message.guild is None
            or message.guild.id != self.guild.id
            or message.channel.id != self.channel_id
            or message.author.bot
            or self.user not in message.mentions
        ):
            return

        try:
            await message.channel.send(
                f"</{COMMAND_NAME} health:{self.menu_id}> checks a service.\n"
                f"</{COMMAND_NAME} restart:{self.menu_id}> restarts it.",
                allowed_mentions=discord.AllowedMentions.none(),
            )
        except discord.Forbidden:
            log.warning("The bot needs Send Messages in its configured channel to reply to mentions.")

    async def setup_hook(self):
        commands = await self.tree.sync(guild=self.guild)
        self.menu_id = next(command.id for command in commands if command.name == COMMAND_NAME)


if __name__ == "__main__":
    settings = json.loads((CONFIG / "bot.json").read_text())
    token = Path("/run/secrets/bot-token").read_text().strip()
    Bot(settings).run(token)
