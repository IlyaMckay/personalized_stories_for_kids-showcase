"""ADR-001: one core, adapters around it; the arrows point inward and two adapters never know each other.

The adapters are listed here; every other module of `app/` is core, so a new module is held to the core's rules until
someone deliberately names it an adapter. Imports are read from the source (every `import`, including those inside
functions), nothing is executed.
"""

from __future__ import annotations

import ast
from pathlib import Path

APP = Path(__file__).resolve().parent.parent / "app"

# Each adapter: its modules (top-level files of app/ or a package under it).
ADAPTERS = {
    "telegram": {"bot"},
    "admin": {"admin"},
    "web": {"web"},
}
ADAPTER_OF = {module: name for name, modules in ADAPTERS.items() for module in modules}
FRAMEWORKS = {"aiogram", "aiohttp", "jinja2", "fastapi", "starlette", "flask", "django"}


def _module_of(path: Path) -> str:
    """The first component under app/: `bot` for app/bot/talk.py, `admin` for app/admin/server.py."""
    return path.relative_to(APP).parts[0].removesuffix(".py")


def _imports(path: Path, source: str | None = None) -> set[str]:
    """Absolute dotted names this file imports; relative imports are resolved against its package."""
    package = ["app", *path.relative_to(APP).parts[:-1]]
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8") if source is None else source)):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = package[: len(package) - node.level + 1]
                prefix = ".".join(base + ([node.module] if node.module else []))
                found |= {f"{prefix}.{alias.name}" for alias in node.names} if not node.module else {prefix}
            else:
                found.add(node.module or "")
    return found


def _app_target(name: str) -> str | None:
    parts = name.split(".")
    return parts[1] if parts[0] == "app" and len(parts) > 1 else None


def _sources():
    return [p for p in APP.rglob("*.py") if "__pycache__" not in p.parts]


def test_the_core_imports_no_framework_and_no_adapter():
    wrong = []
    for path in _sources():
        if _module_of(path) in ADAPTER_OF:
            continue
        for name in _imports(path):
            target = _app_target(name)
            if name.split(".")[0] in FRAMEWORKS or (target and target in ADAPTER_OF):
                wrong.append(f"{path.relative_to(APP.parent)} -> {name}")
    assert not wrong, "core must not know frameworks or adapters (ADR-001):\n" + "\n".join(sorted(wrong))


def test_adapters_do_not_import_each_other():
    wrong = []
    for path in _sources():
        own = ADAPTER_OF.get(_module_of(path))
        if own is None:
            continue
        for name in _imports(path):
            target = _app_target(name)
            if target and ADAPTER_OF.get(target, own) != own:
                wrong.append(f"{path.relative_to(APP.parent)} -> {name}")
    assert not wrong, "adapters talk through the core, never to each other (ADR-001):\n" + "\n".join(sorted(wrong))


# A channel's API, called by name: only an adapter does that (ADR-015). The core speaks through `app/channel.py`.
CHANNEL_CALLS = {"send_message", "send_photo", "send_document", "send_chat_action", "send_invoice", "refund_star_payment",
                 "edit_message_text", "edit_message_reply_markup", "answer_callback_query"}


def _channel_calls(source: str) -> list[tuple[int, str]]:
    return [(node.lineno, node.attr) for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Attribute) and node.attr in CHANNEL_CALLS]


def test_the_core_sends_nothing_itself():
    """ADR-015: the core decides what is said and which ways on are offered; only a channel says it."""
    wrong = []
    for path in _sources():
        if _module_of(path) in ADAPTER_OF:
            continue
        wrong += [f"{path.relative_to(APP.parent)}:{line} .{name}"
                  for line, name in _channel_calls(path.read_text(encoding="utf-8"))]
    assert not wrong, "the core speaks only through its port, app/channel.py (ADR-015):\n" + "\n".join(sorted(wrong))


def test_the_send_check_sees_a_call_by_name():
    """The rule above is only as good as its parser: the core's old way of telling a parent must be caught."""
    old = "async def f(bot, order):\n    await bot.send_message(order.chat_id, 'x')\n    await bot.refund_star_payment(user_id=1)\n"
    assert [name for _, name in _channel_calls(old)] == ["send_message", "refund_star_payment"]
    assert _channel_calls("async def f(channel, order):\n    await channel.tell(order.chat_id, 'x')\n") == []


def test_where_a_parent_is_reached_for_an_order_is_one_place():
    """ADR-015, section 3: the modules that speak to a parent take the order's address from `channel.address`, never
    from `order.chat_id`, so a new channel changes that one function."""
    wrong = []
    for name in ("refunds", "delivery", "executor"):
        path = APP / f"{name}.py"
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Attribute) and node.attr == "chat_id" and isinstance(node.value, ast.Name) \
                    and node.value.id == "order":
                wrong.append(f"{path.relative_to(APP.parent)}:{node.lineno}")
    assert not wrong, "an order's address is channel.address(order):\n" + "\n".join(wrong)


def test_the_bots_and_the_cabinets_telegram_side_of_the_port_are_the_same():
    """Two copies, since two adapters never import each other: what the cabinet uses of the port (telling a parent,
    paying Stars back) must stay the same lines in both."""
    import inspect

    from app.admin import channel
    from app.bot import telegram_channel

    for name in ("__init__", "tell", "refund_stars"):
        bots, cabinets = (getattr(side.TelegramChannel, name) for side in (telegram_channel, channel))
        assert inspect.getsource(bots) == inspect.getsource(cabinets), name


def test_the_check_sees_a_violation():
    """The rule is only as good as its parser: the cabinet's old direct call into the bot must be caught."""
    probe = APP / "admin" / "_probe_violation.py"
    probe.write_text("async def f():\n    from .. import bot as bot_module\n", encoding="utf-8")
    try:
        assert "app.bot" in _imports(probe)
        assert ADAPTER_OF[_app_target("app.bot")] != ADAPTER_OF[_module_of(probe)]
    finally:
        probe.unlink()
