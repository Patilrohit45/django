from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.db.backends.base.client import BaseDatabaseClient
from django.test import SimpleTestCase


class DbshellCommandTestCase(SimpleTestCase):
    def test_command_missing(self):
        msg = (
            "You appear not to have the %r program installed or on your path."
            % connection.client.executable_name
        )
        with self.assertRaisesMessage(CommandError, msg):
            with mock.patch("subprocess.run", side_effect=FileNotFoundError):
                call_command("dbshell")

    def test_command_option_runs_backend_command(self):
        with mock.patch.object(
            connection.client, "runshell_command"
        ) as runshell_command:
            call_command("dbshell", command="SELECT 1")
        runshell_command.assert_called_once_with([], "SELECT 1")

    def test_command_option_short_form(self):
        with mock.patch.object(connection.client, "runshell") as runshell:
            with mock.patch.object(
                connection.client, "runshell_command"
            ) as runshell_command:
                call_command("dbshell", "-c", "SELECT 1")
        runshell_command.assert_called_once_with([], "SELECT 1")
        runshell.assert_not_called()

    def test_without_command_uses_runshell(self):
        with mock.patch.object(connection.client, "runshell") as runshell:
            with mock.patch.object(
                connection.client, "runshell_command"
            ) as runshell_command:
                call_command("dbshell", "extra-arg")
        runshell.assert_called_once_with(["extra-arg"])
        runshell_command.assert_not_called()

    def test_command_option_unsupported_backend(self):
        class UnsupportedClient(BaseDatabaseClient):
            executable_name = "unsupported"

            @classmethod
            def settings_to_cmd_args_env(cls, settings_dict, parameters):
                return [cls.executable_name, *parameters], None

        msg = (
            "The %s database backend does not support the --command option."
            % connection.display_name
        )
        with mock.patch.object(connection, "client", UnsupportedClient(connection)):
            with self.assertRaisesMessage(CommandError, msg):
                call_command("dbshell", command="SELECT 1")

    def test_command_missing_with_command_option(self):
        msg = (
            "You appear not to have the %r program installed or on your path."
            % connection.client.executable_name
        )
        with self.assertRaisesMessage(CommandError, msg):
            with mock.patch("subprocess.run", side_effect=FileNotFoundError):
                call_command("dbshell", command="SELECT 1")
