import os
import subprocess


class BaseDatabaseClient:
    """Encapsulate backend-specific methods for opening a client shell."""

    # This should be a string representing the name of the executable
    # (e.g., "psql"). Subclasses must override this.
    executable_name = None

    def __init__(self, connection):
        # connection is an instance of BaseDatabaseWrapper.
        self.connection = connection

    def __del__(self):
        del self.connection

    @classmethod
    def settings_to_cmd_args_env(cls, settings_dict, parameters):
        raise NotImplementedError(
            "subclasses of BaseDatabaseClient must provide a "
            "settings_to_cmd_args_env() method or override a runshell()."
        )

    def runshell(self, parameters):
        args, env = self.settings_to_cmd_args_env(
            self.connection.settings_dict, parameters
        )
        self._run_shell(args, env)

    def runshell_command(self, parameters, command):
        """
        Run a single command with the database client and exit.

        Subclasses that can support ``dbshell --command`` must override this
        method. The default implementation reports that the option is
        unsupported so third-party backends keep working for interactive
        ``dbshell`` use.
        """
        raise NotImplementedError(
            "The %s database backend does not support the --command option."
            % self.connection.display_name
        )

    def _run_shell(self, args, env, stdin=None):
        env = {**os.environ, **env} if env else None
        kwargs = {"env": env, "check": True}
        if stdin is not None:
            kwargs["input"] = stdin
            kwargs["text"] = True
        subprocess.run(args, **kwargs)
