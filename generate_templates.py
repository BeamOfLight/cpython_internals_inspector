"""Генерация шаблонов из YAML-файла с командами.

Все шаги одной группы выполняются в одном процессе (общее пространство
имён), поэтому состояние сохраняется между шагами. Вывод каждого шага
отделяется маркером и сохраняется в отдельный файл.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml


OUTPUT_DIR = Path("templates/generated")

# Уникальный маркер, по которому режем общий stdout на части.
# Содержит \x00 (NUL), который не встретится в обычном выводе Python.
STEP_MARKER = "\x00__STEP_BOUNDARY__\x00"


def build_script(common: list[list[str]], steps: list[list[str]]) -> str:
    """Собрать один скрипт из common_commands и steps группы.

    common_commands выполняются первыми в том же процессе, поэтому
    переменные, созданные в common, видны шагам группы.
    """
    parts: list[str] = [
        "import sys",
        "",
        "def _cii_run_step(code):",
        "    exec(code, globals())",
        f"    sys.stdout.write({STEP_MARKER!r})",
        "    sys.stdout.flush()",
        "",
    ]

    if steps:
        steps[0] = common + steps[0]
        for step in steps:
            code = "\n".join(step)
            parts.append(f"_cii_run_step({code!r})")
    else:
        for step in common:
            code = "\n".join(step)
            parts.append(f"_cii_run_step({code!r})")

    return "\n".join(parts)


def run_all_steps(
    common: list[list[str]],
    steps: list[list[str]],
    python_version: str,
    group_name: str = "",
) -> list[str]:
    """Выполнить common_commands и steps в одном процессе.

    Возвращает список выводов: сначала для common_commands, затем
    для steps группы. Если процесс упал или в выводе есть Traceback,
    выбрасывает RuntimeError с диагностикой.
    """
    script = build_script(common, steps)
    result = subprocess.run(
        [
            "uv",
            "run",
            "--no-project",
            "-p",
            python_version,
            "python",
            "-c",
            script,
        ],
        capture_output=True,
        text=True,
        timeout=300,
    )

    if result.returncode != 0:
        error = result.stderr.strip() or result.stdout.strip()
        code = "\n".join(["\n".join(step) for step in steps])
        raise RuntimeError(
            f"[{group_name}] py{python_version}: process failed\n"
            f"Code:\n{code}\n"
            f"(returncode={result.returncode}):\n{error}"
        )

    parts = result.stdout.split(STEP_MARKER)
    outputs = parts[:-1]
    if outputs and outputs[0] == "":
        outputs = outputs[1:]

    for idx, output in enumerate(outputs):
        if "Traceback" in output:
            raise RuntimeError(
                f"[{group_name}] py{python_version} step {idx}: "
                f"Traceback in output:\n{output}"
            )

    return outputs


def process_group(
    group_name: str,
    group: dict,
    data: dict,
) -> None:
    common_commands = data.get("common_commands", [])
    code_header = data.get("code_header", "```python")
    code_footer = data.get("code_footer", "```")
    output_header = data.get("output_header", "```")
    output_footer = data.get("output_footer", "```")
    python_versions = group.get("python_versions", [])
    steps = group.get("steps", [])

    assert isinstance(common_commands, list)

    for version in python_versions:
        version = version.replace(".", "")
        print(
            f"[{group_name}] py{version}: "
            f"{len(common_commands)} common + {len(steps)} group steps"
        )
        outputs = run_all_steps(common_commands, steps, version, group_name=group_name)

        for idx, output in enumerate(outputs):
            output = f"{output_header}\n{output}\n{output_footer}"
            out_filename = f"{idx}_out_py{version}.tmpl"
            out_path = OUTPUT_DIR / group_name / out_filename
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(output, encoding="utf-8")

            code = "\n".join(steps[idx]) if idx < len(steps) else ""
            code = f"{code_header}\n{code}\n{code_footer}"
            code_filename = f"{idx}_code_py{version}.tmpl"
            code_path = OUTPUT_DIR / group_name / code_filename
            code_path.write_text(code, encoding="utf-8")

            print(f"  -> {out_path}")
            print(f"  -> {code_path}")


def main(yaml_path: str) -> None:
    with open(yaml_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    groups = data.get("groups", {})

    for group_name, group in groups.items():
        process_group(group_name, group, data)


if __name__ == "__main__":
    yaml_path = "commands.yaml"
    if len(sys.argv) > 2:
        cmd = f"Usage: {sys.argv[0]}"
        print(f"{cmd} <commands.yaml>", file=sys.stderr)
        print(cmd, file=sys.stderr)
        sys.exit(1)

    if len(sys.argv) == 2:
        yaml_path = sys.argv[1]
    main(yaml_path)
