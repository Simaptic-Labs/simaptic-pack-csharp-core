import base64
import json

from simaptic.server.core.db.base import SessionLocal
from simaptic.server.core.exceptions import ModuleValidationException
from simaptic.server.core.module_context import ModuleContext
from simaptic.server.core.module_models import ModuleResult
_PROCESS_FUNCTION_MAP = {
    "asuserw": "0",
    "tokenw": "1",
    "logonw": "2",
}


class Module:
    @staticmethod
    def generate(context: ModuleContext) -> ModuleResult:
        main_menu = context.main_menu
        params = dict(context.params)

        # --- Credential resolution (same pattern as runas.py) ---
        cred_id = params.get("CredID", "")
        if cred_id:
            with SessionLocal() as db:
                cred = main_menu.credentialsv2.get_by_id(db, cred_id)
                if not cred:
                    raise ModuleValidationException("CredID is invalid!")
                if cred.credtype != "plaintext":
                    raise ModuleValidationException(
                        "A CredID with a plaintext password must be used!"
                    )
                if cred.domain:
                    params["Domain"] = cred.domain
                if cred.username:
                    params["UserName"] = cred.username
                params["Password"] = cred.password

        domain = params.get("Domain", "")
        username = params.get("UserName", "")
        password = params.get("Password", "")

        if not domain or not username:
            raise ModuleValidationException(
                "Domain and UserName are required (or supply a CredID)!"
            )
        # Password may be empty (legitimate empty-password accounts)

        # --- Build RunasCs positional args: username password cmd ---
        cmd = params.get("Cmd", "cmd.exe")
        arguments = params.get("Arguments", "")
        if arguments:
            # RunasCs expects the command and args together in the cmd positional
            full_cmd = f"{cmd} {arguments}"
        else:
            full_cmd = cmd

        runascs_args = [username, password, full_cmd]

        # --- Optional flags ---
        if domain:
            runascs_args.extend(["-d", domain])

        proc_func = str(params.get("ProcessFunction", "auto")).lower()
        if proc_func != "auto":
            mapped = _PROCESS_FUNCTION_MAP.get(proc_func)
            if mapped is None:
                raise ModuleValidationException(
                    f"Invalid ProcessFunction '{proc_func}'. "
                    "Use: auto, LogonW, TokenW, or AsUserW."
                )
            runascs_args.extend(["-f", mapped])

        logon_type = str(params.get("LogonType", "2"))
        if logon_type != "2":
            runascs_args.extend(["-l", logon_type])

        timeout = str(params.get("Timeout", "120000"))
        if timeout != "120000":
            runascs_args.extend(["-t", timeout])

        if str(params.get("ForceProfile", False)).lower() in ("true", "1"):
            runascs_args.append("--force-profile")

        # ShowWindow: RunasCs hides windows by default via CREATE_NO_WINDOW.
        # There is no RunasCs flag to show the window, so this option is a
        # no-op for now.  A future version could patch the RunasCs source or
        # add a wrapper flag.

        # --- Compile and return ---
        # The beacon's TaskAssembly.ParseJsonParams extracts JSON values in
        # insertion order and passes them as string[] to Program.Main.
        # Use numbered keys to guarantee order.
        module = context.module
        dot_net_version = params.get("DotNetVersion", "net40").lower()
        obfuscate = context.obfuscate

        script_file = main_menu.dotnet_compiler.compile_task(
            module.compiler_yaml,
            module.name,
            dot_net_version=dot_net_version,
            confuse=obfuscate,
            source_roots=main_menu.modulesv2.csharp_source_roots(module),
            reference_roots=main_menu.modulesv2.csharp_reference_roots(module),
        )

        # Base64-encode each arg individually so commas/colons in
        # passwords or commands survive the beacon's naive JSON parser
        # (ParseJsonParams splits on raw commas).
        filtered_params = {
            str(i): base64.b64encode(arg.encode("utf-8")).decode("utf-8")
            for i, arg in enumerate(runascs_args)
        }

        param_json = json.dumps(filtered_params)
        base64_json = base64.b64encode(
            param_json.encode("utf-8")
        ).decode("utf-8")

        return ModuleResult(
            data=f"{script_file}|,{base64_json}",
            files=[script_file],
        )
