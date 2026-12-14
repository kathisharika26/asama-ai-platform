import subprocess
import platform
import json
import os


HARDWARE_COMMANDS = {
    "cpu": ["lscpu", "-J"],
    "memory": ["free", "-b"],
    "storage": ["lsblk", "-J", "-b", "-o",
                "NAME,SIZE,TYPE,MOUNTPOINT"],
    "disk_usage": ["df", "-B1", "-P"],
    "gpu": ["lspci"],
    "system": ["uname", "-a"],
    "usb": ["lsusb"],
    "uptime": ["uptime"]
}


def parse_hardware_output(tool_name, output):

    if tool_name == "cpu":
        data = json.loads(output)
        return {
            item["field"].rstrip(":"): item["data"]
            for item in data["lscpu"]
        }

    if tool_name == "storage":
        return json.loads(output)

    if tool_name == "memory":
        memory = {}

        for line in output.splitlines():
            parts = line.split()

            if parts and parts[0] == "Mem:":
                memory["ram"] = {
                    "total_bytes": int(parts[1]),
                    "used_bytes": int(parts[2]),
                    "free_bytes": int(parts[3]),
                    "shared_bytes": int(parts[4]),
                    "cache_bytes": int(parts[5]),
                    "available_bytes": int(parts[6])
                }

            elif parts and parts[0] == "Swap:":
                memory["swap"] = {
                    "total_bytes": int(parts[1]),
                    "used_bytes": int(parts[2]),
                    "free_bytes": int(parts[3])
                }

        return memory

    if tool_name == "disk_usage":
        disks = []

        for line in output.splitlines()[1:]:
            parts = line.split(None, 5)

            if len(parts) == 6:
                disks.append({
                    "filesystem": parts[0],
                    "total_bytes": int(parts[1]),
                    "used_bytes": int(parts[2]),
                    "available_bytes": int(parts[3]),
                    "usage_percent": parts[4],
                    "mountpoint": parts[5]
                })

        return {"filesystems": disks}

    if tool_name == "gpu":
        controllers = [
            line for line in output.splitlines()
            if any(
                word in line.lower()
                for word in [
                    "vga",
                    "3d controller",
                    "display controller"
                ]
            )
        ]

        return {"graphics_controllers": controllers}

    if tool_name == "usb":
        return {"usb_devices": output.splitlines()}

    if tool_name == "system":
        return {
            "operating_system": platform.system(),
            "kernel_release": platform.release(),
            "architecture": platform.machine(),
            "system_details": output
        }

    if tool_name == "uptime":
        return {"uptime": output}

    return {"output": output}


def run_hardware_command(tool_name: str) -> str:

    if platform.system() != "Linux":
        return json.dumps({
            "status": "error",
            "message": "Hardware inspection requires Linux."
        })

    if tool_name not in HARDWARE_COMMANDS:
        return json.dumps({
            "status": "error",
            "message": "Unsupported hardware tool."
        })

    try:
        result = subprocess.run(
            HARDWARE_COMMANDS[tool_name],
            capture_output=True,
            text=True,
            timeout=15,
            shell=False,
            env={**os.environ, "LC_ALL": "C"}
        )

        if result.returncode != 0:
            return json.dumps({
                "status": "error",
                "message": result.stderr.strip()
                           or "Command failed."
            })

        output = result.stdout.strip()

        data = parse_hardware_output(tool_name, output)

        is_wsl = (
            "microsoft" in platform.release().lower()
            or bool(os.getenv("WSL_DISTRO_NAME"))
        )

        return json.dumps({
            "status": "success",
            "tool": tool_name,
            "environment": "WSL" if is_wsl else "Linux",
            "data": data
        }, indent=2)

    except FileNotFoundError:
        message = f"Linux command for {tool_name} is missing."

    except subprocess.TimeoutExpired:
        message = "Hardware command timed out."

    except Exception as error:
        message = f"Hardware inspection failed: {error}"

    return json.dumps({
        "status": "error",
        "tool": tool_name,
        "message": message
    })


def get_cpu_info():
    return run_hardware_command("cpu")


def get_memory_info():
    return run_hardware_command("memory")


def get_storage_info():
    return run_hardware_command("storage")


def get_gpu_info():
    return run_hardware_command("gpu")


def get_system_info():
    return run_hardware_command("system")
