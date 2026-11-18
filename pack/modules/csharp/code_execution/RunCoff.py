import base64
import json

from empire.server.core.module_context import ModuleContext
from empire.server.core.module_models import ModuleResult
from empire.server.utils.bof_packer import process_arguments


class Module:
    @staticmethod
    def generate(context: ModuleContext) -> ModuleResult:
        main_menu = context.main_menu
        params = context.params
        script_file = main_menu.dotnet_compiler.serve_runcoff(
            obfuscate=context.obfuscate
        )

        params_dict = {}
        params_dict["Entrypoint"] = params["EntryPoint"]
        params_dict["File"] = params["File"].get_base64_file()
        params_dict["HexData"] = process_arguments(
            params["Format String"], params["Arguments"]
        )

        param_json = json.dumps(params_dict)
        base64_json = base64.b64encode(param_json.encode("utf-8")).decode("utf-8")

        return ModuleResult(data=f"{script_file}|,{base64_json}")
