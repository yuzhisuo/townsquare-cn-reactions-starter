#!/usr/bin/env python3
"""修复 townsquare 中文版的剧本选择、状态恢复与缩放方法误翻译问题。"""
from __future__ import annotations
import datetime as dt
import re
import shutil
import sys
from pathlib import Path

ROOT = Path.cwd()
MENU = ROOT / "src/components/Menu.vue"
EDITION_MODAL = ROOT / "src/components/modals/EditionModal.vue"
STORE = ROOT / "src/store/index.js"
PERSISTENCE = ROOT / "src/store/persistence.js"
REQUIRED = [MENU, EDITION_MODAL, STORE, PERSISTENCE, ROOT / "src/editions.json"]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


def backup(paths: list[Path]) -> Path:
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = ROOT / ".edition-repair-backup" / stamp
    for path in paths:
        if not path.exists():
            continue
        target = dest / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    return dest


def patch_menu() -> int:
    content = read(MENU)
    count = content.count("set缩放")
    content = content.replace("set缩放", "setZoom")
    write(MENU, content)
    return count


def patch_edition_modal() -> list[str]:
    content = read(EDITION_MODAL)
    changes: list[str] = []

    old_click = '@click="setEdition(edition)"'
    new_click = '@click.stop.prevent="selectEdition(edition)"'
    if old_click in content:
        content = content.replace(old_click, new_click)
        changes.append("改用显式剧本选择方法")
    elif new_click not in content:
        raise RuntimeError("无法定位剧本卡片点击事件，项目版本可能不同。")

    old_class = ':class="[\'edition-\' + edition.id]"'
    new_class = ':class="[\'edition-\' + edition.id, { selected: currentEdition.id === edition.id }]"'
    if old_class in content:
        content = content.replace(old_class, new_class)
        changes.append("增加当前剧本高亮")

    if 'computed: mapState(["modals"]),' in content:
        content = content.replace(
            'computed: mapState(["modals"]),',
            'computed: {\n    ...mapState({ modals: state => state.modals, currentEdition: state => state.edition })\n  },'
        )
        changes.append("读取当前剧本状态")
    elif "currentEdition" not in content:
        raise RuntimeError("无法定位 EditionModal 的 computed 配置。")

    marker = "  methods: {\n    openUpload() {"
    method = '''  methods: {\n    selectEdition(edition) {\n      if (!edition || typeof edition.id !== "string") {\n        alert("剧本数据无效，请刷新页面后重试。");\n        return;\n      }\n      this.$store.commit("setEdition", { id: edition.id });\n      this.isCustom = false;\n    },\n    openUpload() {'''
    if marker in content:
        content = content.replace(marker, method)
        changes.append("增加选择数据校验")
    elif "selectEdition(edition)" not in content:
        raise RuntimeError("无法插入 selectEdition 方法。")

    # 只保留实际使用的 mutation，避免同名方法覆盖。
    content = content.replace(
        '...mapMutations(["toggleModal", "setEdition"])',
        '...mapMutations(["toggleModal"])'
    )

    css_marker = "ul.editions .edition {\n"
    if ".edition.selected" not in content and css_marker in content:
        content = content.replace(
            css_marker,
            '''ul.editions .edition {\n  touch-action: manipulation;\n  user-select: none;\n'''
        )
        # scoped nested selected rule after hover
        content = content.replace(
            '''  &:hover {\n    color: red;\n  }\n}''',
            '''  &:hover {\n    color: red;\n  }\n  &.selected {\n    outline: 3px solid #f5d76e;\n    outline-offset: -3px;\n    color: #f5d76e;\n  }\n}'''
        )
        changes.append("增强手机点击和选中反馈")

    write(EDITION_MODAL, content)
    return changes


def patch_store() -> list[str]:
    content = read(STORE)
    changes: list[str] = []

    old_get = '''const getRolesByEdition = (edition = editionJSON[0]) => {\n  return new Map(\n    rolesJSON\n      .filter(r => r.edition === edition.id || edition.roles.includes(r.id))'''
    new_get = '''const getRolesByEdition = (edition = editionJSON[0]) => {\n  const roleIds = Array.isArray(edition && edition.roles) ? edition.roles : [];\n  return new Map(\n    rolesJSON\n      .filter(r => r.edition === edition.id || roleIds.includes(r.id))'''
    if old_get in content:
        content = content.replace(old_get, new_get)
        changes.append("剧本角色列表增加缺省保护")

    old_travel = '''const getTravelersNotInEdition = (edition = editionJSON[0]) => {\n  return new Map(\n    rolesJSON\n      .filter(\n        r =>\n          r.team === "traveler" &&\n          r.edition !== edition.id &&\n          !edition.roles.includes(r.id)'''
    new_travel = '''const getTravelersNotInEdition = (edition = editionJSON[0]) => {\n  const roleIds = Array.isArray(edition && edition.roles) ? edition.roles : [];\n  return new Map(\n    rolesJSON\n      .filter(\n        r =>\n          r.team === "traveler" &&\n          r.edition !== edition.id &&\n          !roleIds.includes(r.id)'''
    if old_travel in content:
        content = content.replace(old_travel, new_travel)
        changes.append("旅行者列表增加缺省保护")

    old_mutation = '''    setEdition(state, edition) {\n      if (editionJSONbyId.has(edition.id)) {'''
    new_mutation = '''    setEdition(state, edition) {\n      if (!edition || typeof edition.id !== "string") return;\n      if (editionJSONbyId.has(edition.id)) {'''
    if old_mutation in content:
        content = content.replace(old_mutation, new_mutation)
        changes.append("剧本 mutation 增加输入校验")

    write(STORE, content)
    return changes


def patch_persistence() -> list[str]:
    content = read(PERSISTENCE)
    changes: list[str] = []
    old = '''  if (localStorage.edition !== undefined) {\n    // this will initialize state.roles for official editions\n    store.commit("setEdition", JSON.parse(localStorage.edition));\n  }'''
    new = '''  if (localStorage.edition !== undefined) {\n    // this will initialize state.roles for official editions\n    try {\n      const storedEdition = JSON.parse(localStorage.edition);\n      if (storedEdition && typeof storedEdition.id === "string") {\n        store.commit("setEdition", storedEdition);\n      } else {\n        localStorage.removeItem("edition");\n      }\n    } catch (error) {\n      localStorage.removeItem("edition");\n    }\n  }'''
    if old in content:
        content = content.replace(old, new)
        changes.append("自动清理损坏的本地剧本状态")
    write(PERSISTENCE, content)
    return changes


def main() -> int:
    missing = [str(p.relative_to(ROOT)) for p in REQUIRED if not p.exists()]
    if missing:
        print("修复失败：请在项目根目录运行。缺少：" + "、".join(missing), file=sys.stderr)
        return 1

    backup_dir = backup(REQUIRED)
    print("已备份原文件到：" + str(backup_dir.relative_to(ROOT)))

    try:
        zoom_count = patch_menu()
        modal_changes = patch_edition_modal()
        store_changes = patch_store()
        persistence_changes = patch_persistence()
    except Exception as exc:
        print("修复失败：" + str(exc), file=sys.stderr)
        print("可从备份恢复：" + str(backup_dir), file=sys.stderr)
        return 1

    print("修复完成：")
    print(f"- 修复 setZoom 误翻译：{zoom_count} 处")
    for item in modal_changes + store_changes + persistence_changes:
        print("- " + item)
    print("\n请继续运行：")
    print("npm run build")
    print('git add . && git commit -m "fix edition selection" && git push')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
