"""Tests for the RunasCs module generate logic.

These tests exercise the credential resolution and argument building in
RunasCs.py by mocking the framework objects (ModuleContext, main_menu,
dotnet_compiler) that aren't available outside a running server.
"""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import json
import base64
import pytest
import sys
import os

# Add the pack modules to the path so we can import RunasCs
sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "pack",
        "modules",
        "csharp",
        "code_execution",
    ),
)

# We need to mock the simaptic imports before importing the module
sys.modules["simaptic"] = MagicMock()
sys.modules["simaptic.server"] = MagicMock()
sys.modules["simaptic.server.core"] = MagicMock()
sys.modules["simaptic.server.core.db"] = MagicMock()
sys.modules["simaptic.server.core.db.base"] = MagicMock()
sys.modules["simaptic.server.core.exceptions"] = MagicMock()
sys.modules["simaptic.server.core.module_context"] = MagicMock()
sys.modules["simaptic.server.core.module_models"] = MagicMock()
sys.modules["simaptic.server.utils"] = MagicMock()
sys.modules["simaptic.server.utils.shellcode_compiler"] = MagicMock()
# Now import the real exceptions
from simaptic.server.core.exceptions import ModuleValidationException

# Make exception classes behave like real exceptions
ModuleValidationException = type("ModuleValidationException", (Exception,), {})
sys.modules["simaptic.server.core.exceptions"].ModuleValidationException = (
    ModuleValidationException
)

# Make ModuleResult a simple container
ModuleResult = type("ModuleResult", (), {"__init__": lambda self, **kw: self.__dict__.update(kw)})
sys.modules["simaptic.server.core.module_models"].ModuleResult = ModuleResult

import RunasCs as runascs_module


def _make_context(params, cred=None):
    """Build a minimal ModuleContext mock with the given params."""
    main_menu = MagicMock()
    main_menu.dotnet_compiler.compile_task.return_value = "/tmp/fake_assembly.dll"
    main_menu.modulesv2.csharp_source_roots.return_value = []
    main_menu.modulesv2.csharp_reference_roots.return_value = []

    if cred is not None:
        main_menu.credentialsv2.get_by_id.return_value = cred
    else:
        main_menu.credentialsv2.get_by_id.return_value = None

    module = MagicMock()
    module.compiler_yaml = "fake_yaml"
    module.name = "RunasCs"

    context = MagicMock()
    context.main_menu = main_menu
    context.params = params
    context.module = module
    context.obfuscate = False
    context.beacon_language = "csharp"

    return context


def _decode_args(result):
    """Extract the RunasCs args from a ModuleResult.

    Each arg value is base64-encoded in the JSON to survive the beacon's
    naive comma-splitting parser.
    """
    # data format: "script_file|,base64_json"
    _, b64_json = result.data.split("|,")
    param_dict = json.loads(base64.b64decode(b64_json))
    return [
        base64.b64decode(v).decode("utf-8")
        for v in param_dict.values()
    ]


class TestRunasCsGenerate:
    def test_manual_credentials(self):
        """Manual Domain + UserName + Password produces valid RunasCs args."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "admin",
            "Password": "P@ssw0rd",
            "Cmd": "whoami",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(_make_context(params))

        args = _decode_args(result)
        assert args[0] == "admin"
        assert args[1] == "P@ssw0rd"
        assert args[2] == "whoami"
        assert "-d" in args
        assert args[args.index("-d") + 1] == "CORPA"

    def test_credid_resolution(self):
        """CredID resolves to plaintext cred and populates args."""
        cred = SimpleNamespace(
            credtype="plaintext",
            domain="TESTDOM",
            username="svc_account",
            password="Secret123",
        )
        params = {
            "Credentials": "CredID",
            "CredID": "42",
            "Domain": "",
            "UserName": "",
            "Password": "",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(
                _make_context(params, cred=cred)
            )

        args = _decode_args(result)
        assert args[0] == "svc_account"
        assert args[1] == "Secret123"
        assert "-d" in args
        assert args[args.index("-d") + 1] == "TESTDOM"

    def test_credid_non_plaintext_rejected(self):
        """CredID pointing to an NTLM hash raises ModuleValidationException."""
        cred = SimpleNamespace(
            credtype="hash",
            domain="CORPA",
            username="admin",
            password="aad3b435b51404ee:",
        )
        params = {
            "Credentials": "CredID",
            "CredID": "99",
            "Domain": "",
            "UserName": "",
            "Password": "",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            with pytest.raises(ModuleValidationException, match="plaintext"):
                runascs_module.Module.generate(
                    _make_context(params, cred=cred)
                )

    def test_empty_password_allowed(self):
        """Empty password string is passed through, not rejected as missing."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "guest",
            "Password": "",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(_make_context(params))

        args = _decode_args(result)
        assert args[0] == "guest"
        assert args[1] == ""  # empty password passed through
        assert args[2] == "cmd.exe"

    def test_missing_username_rejected(self):
        """Missing UserName raises ModuleValidationException."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "",
            "Password": "pass",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            with pytest.raises(
                ModuleValidationException, match="UserName is required"
            ):
                runascs_module.Module.generate(_make_context(params))

    def test_empty_domain_allowed(self):
        """Empty Domain is valid — RunasCs defaults to local machine."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "",
            "UserName": "admin",
            "Password": "pass",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(_make_context(params))

        args = _decode_args(result)
        assert args[0] == "admin"
        assert "-d" not in args

    def test_process_function_mapping(self):
        """ProcessFunction 'LogonW' maps to '-f 2', 'TokenW' to '-f 1', etc."""
        for func_name, expected_flag in [
            ("LogonW", "2"),
            ("TokenW", "1"),
            ("AsUserW", "0"),
        ]:
            params = {
                "Credentials": "Manual",
                "CredID": "",
                "Domain": "CORPA",
                "UserName": "admin",
                "Password": "pass",
                "Cmd": "cmd.exe",
                "Arguments": "",
                "ProcessFunction": func_name,
                "LogonType": "2",
                "ForceProfile": False,
                "ShowWindow": False,
                "Timeout": "120000",
            }

            with patch.object(
                sys.modules["simaptic.server.core.db.base"],
                "SessionLocal",
                MagicMock,
            ):
                result = runascs_module.Module.generate(
                    _make_context(params)
                )

            args = _decode_args(result)
            assert "-f" in args, f"Expected -f flag for {func_name}"
            assert (
                args[args.index("-f") + 1] == expected_flag
            ), f"{func_name} should map to {expected_flag}"

    def test_invalid_process_function_rejected(self):
        """Invalid ProcessFunction value raises ModuleValidationException."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "admin",
            "Password": "pass",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "InvalidFunc",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            with pytest.raises(
                ModuleValidationException, match="Invalid ProcessFunction"
            ):
                runascs_module.Module.generate(_make_context(params))

    def test_arguments_appended_to_cmd(self):
        """Arguments are appended to Cmd in the positional arg."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "admin",
            "Password": "pass",
            "Cmd": "cmd.exe",
            "Arguments": "/c whoami",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(_make_context(params))

        args = _decode_args(result)
        assert args[2] == "cmd.exe /c whoami"

    def test_logon_type_and_timeout_flags(self):
        """Non-default LogonType and Timeout produce the correct flags."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "admin",
            "Password": "pass",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "9",
            "ForceProfile": True,
            "ShowWindow": False,
            "Timeout": "0",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(_make_context(params))

        args = _decode_args(result)
        assert "-l" in args
        assert args[args.index("-l") + 1] == "9"
        assert "-t" in args
        assert args[args.index("-t") + 1] == "0"
        assert "--force-profile" in args

    def test_force_profile_false_omits_flag(self):
        """ForceProfile=False must NOT produce --force-profile."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "admin",
            "Password": "pass",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(_make_context(params))

        args = _decode_args(result)
        assert "--force-profile" not in args

    def test_force_profile_string_false_omits_flag(self):
        """ForceProfile='False' (string) must NOT produce --force-profile."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "admin",
            "Password": "pass",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": "False",
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(_make_context(params))

        args = _decode_args(result)
        assert "--force-profile" not in args

    def test_comma_in_password_survives_encoding(self):
        """Password containing a comma is preserved through base64 encoding."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "admin",
            "Password": "P@ss,word",
            "Cmd": "cmd.exe",
            "Arguments": "",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(_make_context(params))

        args = _decode_args(result)
        assert args[1] == "P@ss,word"

    def test_colon_in_command_survives_encoding(self):
        """Command containing colons is preserved through base64 encoding."""
        params = {
            "Credentials": "Manual",
            "CredID": "",
            "Domain": "CORPA",
            "UserName": "admin",
            "Password": "pass",
            "Cmd": "C:\\Windows\\System32\\cmd.exe",
            "Arguments": "/c echo foo:bar,baz",
            "ProcessFunction": "auto",
            "LogonType": "2",
            "ForceProfile": False,
            "ShowWindow": False,
            "Timeout": "120000",
        }

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(_make_context(params))

        args = _decode_args(result)
        assert args[2] == "C:\\Windows\\System32\\cmd.exe /c echo foo:bar,baz"


class TestRunasCsListenerMode:
    """Tests for Listener mode — shellcode injection as the target user."""

    _BASE_PARAMS = {
        "Credentials": "Manual",
        "CredID": "",
        "Domain": "CORPA",
        "UserName": "admin",
        "Password": "P@ssw0rd",
        "Mode": "Listener",
        "Cmd": "cmd.exe",
        "Arguments": "",
        "ProcessFunction": "auto",
        "LogonType": "2",
        "ForceProfile": False,
        "ShowWindow": False,
        "Timeout": "120000",
        "Listener": "http",
        "Language": "powershell",
        "ProcessName": "notepad.exe",
    }

    def test_listener_generates_inject_args(self):
        """Listener mode produces --inject marker with creds and shellcode."""
        params = dict(self._BASE_PARAMS)
        ctx = _make_context(params)
        fake_sc = b"\xcc\x90\x90\x90"
        sys.modules[
            "simaptic.server.utils.shellcode_compiler"
        ].generate_pic_shellcode = MagicMock(return_value=fake_sc)
        # Re-import to pick up the mock
        import importlib
        importlib.reload(runascs_module)

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(ctx)

        args = _decode_args(result)
        assert args[0] == "--inject"
        assert args[1] == "admin"
        assert args[2] == "P@ssw0rd"
        assert args[3] == "CORPA"
        assert args[4] == "notepad.exe"
        # args[5] is base64 shellcode — decode and check raw bytes
        sc_decoded = base64.b64decode(args[5])
        assert sc_decoded == fake_sc

    def test_listener_custom_process_name(self):
        """ProcessName option controls the sacrificial process."""
        params = dict(self._BASE_PARAMS, ProcessName="svchost.exe")
        ctx = _make_context(params)
        sys.modules[
            "simaptic.server.utils.shellcode_compiler"
        ].generate_pic_shellcode = MagicMock(return_value=b"\xcc")
        import importlib
        importlib.reload(runascs_module)

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(ctx)

        args = _decode_args(result)
        assert args[4] == "svchost.exe"

    def test_listener_missing_listener_rejected(self):
        """Mode=Listener with empty Listener raises ModuleValidationException."""
        params = dict(self._BASE_PARAMS, Listener="")
        ctx = _make_context(params)

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            with pytest.raises(ModuleValidationException, match="Listener is required"):
                runascs_module.Module.generate(ctx)

    def test_command_mode_uses_cmd(self):
        """When Mode is Command, Cmd and Arguments are used normally."""
        params = dict(self._BASE_PARAMS, Mode="Command", Listener="", Cmd="whoami", Arguments="/priv")
        ctx = _make_context(params)

        with patch.object(
            sys.modules["simaptic.server.core.db.base"],
            "SessionLocal",
            MagicMock,
        ):
            result = runascs_module.Module.generate(ctx)

        args = _decode_args(result)
        assert args[2] == "whoami /priv"
