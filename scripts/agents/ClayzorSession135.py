"""Local SessionStart handler. No dependency on the installer, Git or network."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
import sys
import tempfile
import time

# Base and optional UI profiles are pinned independently. AGENTS.md is live project policy.
CURRENT = "1.2"
DELEGATION = ".agents/skills/clayzor-delegation/SKILL.md"
PIN = {
    DELEGATION: "4d1f76cd5af8cc1086e2c3726716ba2d1edbaa3c7ce19cf6d29107b53abcb5a8",
    '.agents/skills/clayzor-acceptance/SKILL.md': '52805f43bf951c955af689739678ae7bb70944eadc91727fd23b5236b5546861',
    '.agents/skills/clayzor-acceptance/scripts/check.py': '9be212e17736566d0e79db98840c4917dace14c498e981bfdf419c3d9f1f6233',
    '.agents/skills/clayzor-acceptance/scripts/test_check.py': '6584095d50f936c062bc5a7d942b036e3debe89e28091ef875f55e841bec5b25',
    '.agents/skills/clayzor-architecture/SKILL.md': '2881f5abed8a532571754ef1a904088b6f55fa88e1a7dcecfec251f99f2dbc04',
    '.agents/skills/clayzor-goal/SKILL.md': '390924117b5712e75f6cf7e9ea513a22553a8d9dc1dfc40f356453aaf767e751',
    '.agents/skills/clayzor-implementation/SKILL.md': '8dc7210b3e82463f905dc35bd6aa1eeea6dfac782e2dd4827b5018f89d07b6f3',
    '.agents/skills/clayzor-legacy-audit/SKILL.md': 'b0699cc5902ec7affcbdbaa8fadabfee9564dac9ee0aef2218ea7d6f70591406',
    '.agents/skills/clayzor-review/SKILL.md': '963c317b75bcc41ae241d780b77f8217e7d46c171582ee50d7df7375619249f8',
}
UI_EXTRA = ("ui-migration", "ui-layout", "ui-validation")
UI_PIN = {
    '.agents/skills/clayzor-ui-layout/SKILL.md': '27ef13bae8555eadc7f1aba142d5342d72c2eba61ed68585543b7ee6883e7fae',
    '.agents/skills/clayzor-ui-layout/references/layout.md': '11f4ea3b54977bc993afee32dbd4a31b57db83e4fff6980487842b38247f3676',
    '.agents/skills/clayzor-ui-layout/references/patterns.md': '5852fb3c1bf7010b809de5d40f69485581540743bf8a1a49e5e964f4756ba37b',
    '.agents/skills/clayzor-ui-layout/references/persons.md': '6a0b79ffc2637a85d614791ca14af880d949dc39b9780b4fa34298333bb9105e',
    '.agents/skills/clayzor-ui-migration/SKILL.md': '9bd2f9fda3e10eca3822a1314e02d3c52706dcb4a3ce8f2ea7f131a0112afa5a',
    '.agents/skills/clayzor-ui-migration/references/map.md': 'ab0078c98942c1c32f39b943ed48bd8b1eae5083798a4fcb081508a2e66417a6',
    '.agents/skills/clayzor-ui-validation/SKILL.md': '6381fa062691be50f980ad1caa97b61898487e998cd856e4ea764eedf85fdba8',
    '.agents/skills/clayzor-ui-validation/references/PersonsSearchUiExample.cs.txt': '88a88989b31746f4305125416872c14c4dbd4c188c6ce351cd6745e28cdc533e',
    '.agents/skills/clayzor-ui-validation/references/budget.example.json': 'f67e05157d979b856a326a0c7a957878bdae91677d0890ad8cc355a943d202f8',
    '.agents/skills/clayzor-ui-validation/references/commands.md': '4ff76d539534f7e2bd6173b83964f5ed85cdfaf1b34cee5191d96cf0512cf2e1',
    '.agents/skills/clayzor-ui-validation/references/inventory.json': '63d614e9a0c622de2721ff92755e5128244a3c354a049756680cb6bd663d0438',
    '.agents/skills/clayzor-ui-validation/references/locations.json': 'cfbc48bbcfd92ffeda7662ffdcadfdebb6fe88222f0152769db6cf6453e64c58',
    '.agents/skills/clayzor-ui-validation/references/medicaltests.json': 'e1489e5d7f01342e9c39cb8c07b41f6601a17b509a5019b052641a76f9d7be23',
    '.agents/skills/clayzor-ui-validation/references/persons-browse.json': 'b82e6b7953ca02a508054ec4fcf90944cf563b2d195fa838de845d7f6a2babde',
    '.agents/skills/clayzor-ui-validation/references/persons-search.json': '098fe7b9c3f03146654ee752ba6137580fc983275c125443dafe9b83e1d88198',
    '.agents/skills/clayzor-ui-validation/references/resources.json': 'c291ba93ac91908d8f5f38c417c3cd990bc15a0be53f0a95fdcb44080bf04578',
    '.agents/skills/clayzor-ui-validation/references/stores.json': '9dcd085f419f38f877dd897e7917ccc566c33c5338b621b8d58a5a6053dab848',
    '.agents/skills/clayzor-ui-validation/references/themes.json': '9f5840ff4cd33103c1b84c7d5970935683b15ccacf0c29cfac86085033ef0315',
    '.agents/skills/clayzor-ui-validation/references/users.json': 'cbad763248717b92f40f15f8245cdf5b94d3dc89a3e03cd6d892bda621dd975f',
    'scripts/agents/ClayzorUiCheck.py': 'b89514a1dce740ebb3faf1667016653ec8185600489f2b19faf22fa7a3a08b64',
    'scripts/agents/test_ui.py': 'd355ac9a47085aa4999c4ee8ceb73ee0b28023a4f86ac7c766f62169a6742880',
}


# SessionStart alone may fall back to a complete earlier release.
# Each delta reverses one release. Never mix hashes on a per-file basis.
V11_HASHES = {
    '.agents/skills/clayzor-acceptance/SKILL.md': 'd094820c6da43c5f7025fb865dc6bf1e5bf80273e254d3702701fc759f1ed0bb',
    '.agents/skills/clayzor-implementation/SKILL.md': '979ae147944ee3a8ff6156afa95395f32ef2f50305271c9a50a0587ecb662478',
    '.agents/skills/clayzor-review/SKILL.md': '9c7b280dd75307154015896a36485d69f16c484f47b71131a9b16becb49d93a5',
    '.agents/skills/clayzor-ui-validation/SKILL.md': '8e03fb8dd338f750504865e2ea525d38f64c0232cef30deaf7aa208ef7135f85',
    '.agents/skills/clayzor-ui-validation/references/commands.md': '30079cf9e1dd2a99ef2c98892cb111dd44482a809dd85c713dd9d2c1b14efbdf',
    'scripts/agents/ClayzorUiCheck.py': 'dd9ad9bf42f2b9646cdd8cd6540fa1f8c37135107755d62550997ea061cf3841',
    'scripts/agents/test_ui.py': 'b38494d26a35e12618963b930b9f6cec9dd6f327e14e3f002ba0b031eeb7d1a9',
}
V1_HASHES = {
    '.agents/skills/clayzor-acceptance/SKILL.md': '203aad571345d4c69277a97c130a76772a35642cf49e8704cd9ea0e278eadd0b',
    '.agents/skills/clayzor-implementation/SKILL.md': '4b7bb4191909571c2660c298d0df3f72ac74bbf7107357cfeeb61c518c9e8ded',
    '.agents/skills/clayzor-legacy-audit/SKILL.md': '765c865065472a40a5885acc06d744b637e2fda341953f343e253d95b1c1d82d',
    '.agents/skills/clayzor-review/SKILL.md': 'd4eb566bcd7aa7a92a19d9bff3e35fb2332bcd5341258f34f29b1d8bc982cc2e',
    '.agents/skills/clayzor-ui-layout/SKILL.md': '3b4d5ce9dd3677f3170f7561d4df4acd541ddac031800b430c6d691c8c11173a',
    '.agents/skills/clayzor-ui-layout/references/layout.md': 'd70ac0beb2e1bb5b3f36c9481fffa980f041b1ba80bcf37a71671548b530142c',
    '.agents/skills/clayzor-ui-migration/SKILL.md': '45d78ec94a5209b225373dffb22e10c4efa794ba60eb9c7247a9104b1730e438',
    '.agents/skills/clayzor-ui-migration/references/map.md': '3c2f01b3759a92ace8de316493bff21de32e9ee3a98e3b9218c1abf243ca31b9',
    '.agents/skills/clayzor-ui-validation/SKILL.md': 'f0070e5d6a3b3720ad231c0261934916dbec71ccce46d3cdfa55f963c3f8be5b',
    '.agents/skills/clayzor-ui-validation/references/budget.example.json': '1aff2f61c74289ef54d23ec5d4b09b408e44e4e567114c99ca0843f0d73038d7',
    '.agents/skills/clayzor-ui-validation/references/commands.md': '1ec677a059ae3e79f2fba81440d43b34b2ad540f875f1cfb12930654885872c6',
    'scripts/agents/ClayzorUiCheck.py': '4cc9456244715b7d1a9e22fa0d59a7821c6570d4466e7c61de0aeb4c37ba7539',
    'scripts/agents/test_ui.py': '6c4f630309001e18c0acd90160df13371df5710f296858cd7462b6a3b714d7bd',
}
V11_ADDED = (".agents/skills/clayzor-ui-validation/references/stores.json",)


EDITOR_DIR = ".agents/skills/clayzor-editor-conventions"
EDITOR_PIN = {
    ".agents/skills/clayzor-editor-conventions/SKILL.md": "bc780104b5238db9587ed5838e05657051e35e1b6008a7341fd6af63cfcfd6f5",
    ".agents/skills/clayzor-editor-conventions/references/stores.md": "8421eb9d417fe854925814fd2d1d3c115b98371418fb0363969d89d460a2389a",
}


DOCUMENT_DIR = ".agents/skills/clayzor-document-forms"
# Keep each release as a complete profile. A worktree may still use the
# previous eight files while the other client has already updated.
PREVIOUS_DOCUMENT_PIN = {
    ".agents/skills/clayzor-document-forms/SKILL.md": "0212a031b112f415d2591d05a6b5d1d57444408ecfff6ebbcd421f68e865b6fd",
    ".agents/skills/clayzor-document-forms/references/acceptance.md": "d69f545b6a499ae61fb427e4a743d90c06d017a945b9429bc4106c2a718d025d",
    ".agents/skills/clayzor-document-forms/references/families.md": "734b47c3ff00d7188da09a6c97d9e4656accd0a04b6d42c0e545e48a75444e63",
    ".agents/skills/clayzor-document-forms/references/implementation.md": "f812868198c5241ab9272f24bbdcfc2f2072914a2a3d613989abaad9e11d25a2",
    ".agents/skills/clayzor-document-forms/references/passport.md": "d8fdacb93af89ba04565bd91d3a42ef563396cfa548798c3932577c100bf2c84",
    ".agents/skills/clayzor-document-forms/references/sections.md": "e59e6ed4cd0ae7fc7c14bcf301ee5e02044bd4dbb2accc9f9bf18caba233c7cb",
    ".agents/skills/clayzor-document-forms/references/signatures.md": "630ba0e96981124df82f48944f01b7e5688fe59f8e8c507a1b419242e4067fb6",
    ".agents/skills/clayzor-document-forms/references/workflow.md": "708034f72d808f96637ff1be82dca2c440a24236d5746bb1a35fecd8bf3f860d",
}
EIGHTH_DOCUMENT_PIN = {
    **PREVIOUS_DOCUMENT_PIN,
    ".agents/skills/clayzor-document-forms/SKILL.md": "b43a4eb5111ba334257d46eaa4d7b0b371017596132591bb27169ac5a1fee7f8",
    ".agents/skills/clayzor-document-forms/references/acceptance.md": "40ceedcacb61677b11dd7663d2113099f8b4ee0b2ac705233849fa2751c1e885",
    ".agents/skills/clayzor-document-forms/references/implementation.md": "dd843d2cc4c53f42d52a46a514c108eeedf3584d25666c2e63f003bf339a7f4e",
    ".agents/skills/clayzor-document-forms/references/sections.md": "d9a1793edc0ef8270699f161114b8a7768067c10a2dde571ed299bc39628dcbd",
    ".agents/skills/clayzor-document-forms/references/signatures.md": "9b0afb2650707aec67f355dffeb81810ea645bd431c651166cd05a0efdeb9d94",
}
SZ_FIRST_DOCUMENT_PIN = {
    **EIGHTH_DOCUMENT_PIN,
    ".agents/skills/clayzor-document-forms/references/families.md": "de44baa84c474a798972b5caff1af44f5bf5d821eb1a42ab5a0867b0317ae5ab",
    ".agents/skills/clayzor-document-forms/references/implementation.md": "506d237049fc4fb5b9c5a8f11ffaa11a86d82050c8c9e483d2d796d4d16eaffe",
}
SZ_EDITOR_DOCUMENT_PIN = {
    **EIGHTH_DOCUMENT_PIN,
    ".agents/skills/clayzor-document-forms/references/families.md": "0c32613f118c94237ab9749e9da9abb0fdd850b0adfee2c60ff0ea71c2d0af71",
    ".agents/skills/clayzor-document-forms/references/implementation.md": "506d237049fc4fb5b9c5a8f11ffaa11a86d82050c8c9e483d2d796d4d16eaffe",
}
SZ_FAMILY_DOCUMENT_PIN = {
    **EIGHTH_DOCUMENT_PIN,
    ".agents/skills/clayzor-document-forms/references/families.md": "1518504085131e7572040c33c77857c4e37f7b08fd2713757962024ce6cbcd41",
    ".agents/skills/clayzor-document-forms/references/implementation.md": "c9efa79d2a066a1552d6354bb45c2f7f9e872d57bb1c8b8a709885a9aa82aa65",
}
SZ_SIGNATURE_DOCUMENT_PIN = {
    **SZ_FAMILY_DOCUMENT_PIN,
    ".agents/skills/clayzor-document-forms/references/families.md": "58d5718f890ac6c7ffe5be527959ad53baa490c30ab01be5947141acaf666594",
    ".agents/skills/clayzor-document-forms/references/signatures.md": "bdd0d1b842e255acf21d0f826abf80c4eb79a32afe2f77b1310a24b9f3c7d1e2",
}
SZ_PRINT_DOCUMENT_PIN = {
    **SZ_SIGNATURE_DOCUMENT_PIN,
    ".agents/skills/clayzor-document-forms/SKILL.md": "a28ef52ae889746191d8cd58490775f10723b217a11d61792f2923835cba8087",
    ".agents/skills/clayzor-document-forms/references/families.md": "b731980df0309e7861f98efa24f92ab023285f751071d2d36b07d5376b0987ea",
    ".agents/skills/clayzor-document-forms/references/implementation.md": "85126eb909ceda07d85f3671048832c9fe30c6f37a660d492858f5f5dd1519ba",
}
SZ_ARCHIVE_DOCUMENT_PIN = {
    **SZ_PRINT_DOCUMENT_PIN,
    ".agents/skills/clayzor-document-forms/SKILL.md": "9bba0f4e9e853fd538c8bad0d044aba1a58c157f1585a50bbe4cd35d78435cf3",
    ".agents/skills/clayzor-document-forms/references/implementation.md": "a66640540bd1d70c1bc2df4a1490abf632a111af8cf031354054c36970292a64",
    ".agents/skills/clayzor-document-forms/references/signatures.md": "865e440bd873ad1d4051d04797ac741aa32f66054617f74e5cd90bfe25d54100",
}
SZ_NINTH_DOCUMENT_PIN = {
    **SZ_ARCHIVE_DOCUMENT_PIN,
    ".agents/skills/clayzor-document-forms/SKILL.md": "d1ce98a430dc4544c77636b6eb0066bc0629ce720912ac83f85e2821484177bc",
    ".agents/skills/clayzor-document-forms/references/sections.md": "95b5426d5d5062dc967be24d1f0644101ff03447930a4b5630e6229229bd180d",
}
DOCUMENT_PIN = {
    **SZ_NINTH_DOCUMENT_PIN,
    ".agents/skills/clayzor-document-forms/SKILL.md": "d6999d39c12a112dde83328e401c6fffb842c7fe859988b87c21872c6115da91",
    ".agents/skills/clayzor-document-forms/references/sections.md": "3209ea2aa084ff3438b9c1d8094a2e574159ab22e12a763e26c1cce3ee457479",
    ".agents/skills/clayzor-document-forms/references/implementation.md": "3993a6ef05eb5cab3193234cd3d396bb49826ee8957f4da422326fdd67f31e02",
    ".agents/skills/clayzor-document-forms/references/families.md": "c1c58790cb805005034f99d2d1b9389f8488e3148db4e28a4745b12e34e90c76",
}
# Before SessionStart supported documents, Vacation shipped six files for manual reading.
VACATION_PIN = {rel: sha for rel, sha in PREVIOUS_DOCUMENT_PIN.items()
                if not rel.endswith(("/workflow.md", "/families.md"))}
VACATION_PIN[DOCUMENT_DIR + "/SKILL.md"] = "2a288e91185b6c2cde453a3f922c5ae3c090914edaf3ee876f19a6aec9e9af49"


def active_pins(root):
    if os.path.lexists(root / DOCUMENT_DIR):
        return {**PIN, **UI_PIN, **EDITOR_PIN, **DOCUMENT_PIN}
    # The editor profile is an overlay on the complete UI 1.2 + delegation release.
    if os.path.lexists(root / EDITOR_DIR):
        return {**PIN, **UI_PIN, **EDITOR_PIN}
    # Legacy worktrees may not have any UI files. Never trust a partial overlay.
    if any(os.path.lexists(root / rel) for rel in UI_PIN) or any(
        os.path.lexists(root / ".agents/skills" / ("clayzor-" + name)) for name in UI_EXTRA
    ):
        return {**PIN, **UI_PIN}
    return PIN


HOME = Path.home()
STATE = HOME / ".clayzor-start"
CORE = ("architecture", "acceptance", "delegation")
EXTRA = ("goal", "review", "legacy-audit", "implementation")
CLIENTS = ("kimi", "codex")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def regular(path):
    info = path.lstat()
    return (stat.S_ISREG(info.st_mode) and not path.is_symlink()
            and not getattr(info, "st_file_attributes", 0) & 0x400)


def project(cwd):
    if not cwd.is_absolute():
        return None
    if os.name == "nt" and str(cwd).startswith("\\\\") and not str(cwd).startswith("\\\\?\\"):
        return None
    folder = cwd.resolve()
    for root in [folder, *folder.parents]:
        if ((root / "Clayzor.sln").is_file() and (root / "src").is_dir()
                and (root / ".git").exists()):
            return root
    return None


PRE_TABLE_IMPLEMENTATION = "3d37a9dee9b23018957db56705022b5543d18b05298e50a0a03b466a8d96a203"
PRE_ERROR_EDITOR = "a6a8d0803e7b27735e0d0799246f676d9e9031ce497287dc3e0df2e7fa82d6bd"
PRE_ERROR_VALIDATION = "f203e98e3fdabd2df627dbb4d248f8f7b173d109285725959f1458ed6fc787b7"
PRE_DIALOG_EDITOR = "f16939740ea07a8b791104a9f0830066d16180d8aec1b5d068d6fc9dd44d2b3d"


def verified(root, *, version=CURRENT, legacy=False, previous_editor=False, previous_table=False,
             previous_documents=False, eighth_documents=False, vacation=False, sz_profile=None):
    pins = active_pins(root)
    require(version in (CURRENT, "1.1", "1"), "Unknown release")
    if version != CURRENT:
        pins = {rel: V11_HASHES.get(rel, sha) for rel, sha in pins.items()}
    if version == "1":
        require(not any(os.path.lexists(root / rel) for rel in V11_ADDED), "Mixed releases")
        pins = {rel: V1_HASHES.get(rel, sha) for rel, sha in pins.items()
                if rel not in V11_ADDED}
    require(not os.path.lexists(root / "AGENTS.override.md"), "AGENTS.override.md")
    rules = root / "AGENTS.md"
    require(rules.is_file() and regular(rules) and rules.resolve() == rules, "AGENTS.md")
    document = DOCUMENT_DIR + "/SKILL.md" in pins
    require(rules.stat().st_size <= 256 * 1024, "AGENTS.md")
    if sz_profile is not None:
        require(document and sz_profile in ("initial", "editor", "family", "signature", "print", "archive", "ninth") and
                not (eighth_documents or vacation or previous_documents), DOCUMENT_DIR)
        specific = {"initial": SZ_FIRST_DOCUMENT_PIN, "editor": SZ_EDITOR_DOCUMENT_PIN,
                    "family": SZ_FAMILY_DOCUMENT_PIN, "signature": SZ_SIGNATURE_DOCUMENT_PIN,
                    "print": SZ_PRINT_DOCUMENT_PIN, "archive": SZ_ARCHIVE_DOCUMENT_PIN,
                    "ninth": SZ_NINTH_DOCUMENT_PIN}[sz_profile]
        pins = {**PIN, **UI_PIN, **EDITOR_PIN, **specific}
    if eighth_documents:
        require(document and not vacation and not previous_documents, DOCUMENT_DIR)
        pins = {**PIN, **UI_PIN, **EDITOR_PIN, **EIGHTH_DOCUMENT_PIN}
    if previous_documents:
        require(document and not vacation, DOCUMENT_DIR)
        pins = {**PIN, **UI_PIN, **EDITOR_PIN, **PREVIOUS_DOCUMENT_PIN}
    if vacation:
        require(document and b"clayzor-document-forms/references/families.md" not in rules.read_bytes()
                and not any(os.path.lexists(root / rel) for rel in DOCUMENT_PIN if rel not in VACATION_PIN),
                DOCUMENT_DIR)
        pins = {**PIN, **UI_PIN, **EDITOR_PIN, **VACATION_PIN}
    if document:
        require(not (legacy or previous_editor or previous_table) and version == CURRENT, DOCUMENT_DIR)
    else:
        require(b"clayzor-document-forms" not in rules.read_bytes(), DOCUMENT_DIR)
    if previous_table:
        require(rules.stat().st_size <= 256 * 1024 and b"TablePermissions" not in rules.read_bytes(), "AGENTS.md")
        pins = {**pins, ".agents/skills/clayzor-implementation/SKILL.md": PRE_TABLE_IMPLEMENTATION}
    editor = EDITOR_DIR + "/SKILL.md" in pins
    if previous_editor:
        require(rules.stat().st_size <= 256 * 1024, EDITOR_DIR)
        instructions = rules.read_bytes()
        require("ClayDialogActions и ошибок ClayErrorBar".encode() not in instructions, EDITOR_DIR)
        pins = {**pins, ".agents/skills/clayzor-ui-validation/SKILL.md": PRE_ERROR_VALIDATION}
        if editor:
            pins[EDITOR_DIR + "/SKILL.md"] = PRE_ERROR_EDITOR if b"ClayDialogActions" in instructions else PRE_DIALOG_EDITOR
    if editor:
        require(not legacy and version == CURRENT, EDITOR_DIR)
    else:
        require(rules.stat().st_size <= 256 * 1024 and
                b"clayzor-editor-conventions" not in rules.read_bytes(), EDITOR_DIR)
    if legacy or version != CURRENT:
        # Only complete pre-delegation worktrees can use the old profiles.
        require(not os.path.lexists((root / DELEGATION).parent), DELEGATION)
        require(rules.stat().st_size <= 256 * 1024 and
                b"clayzor-delegation" not in rules.read_bytes(), DELEGATION)
        pins = {rel: sha for rel, sha in pins.items() if rel != DELEGATION}
    docs = {}
    for rel, expected in pins.items():
        path = root/rel
        require(
            path.is_file() and regular(path) and path.resolve() == path
            and path.stat().st_size <= 256 * 1024, rel
        )
        raw = path.read_bytes().replace(b"\r\n", b"\n")
        actual = hashlib.sha256(raw).hexdigest()
        # Persons Browser 04 adds three JS tests in the kimi worktree.
        persons_suite = (rel == "scripts/agents/ClayzorUiCheck.py" and version == CURRENT
                         and expected == "b89514a1dce740ebb3faf1667016653ec8185600489f2b19faf22fa7a3a08b64"
                         and actual == "9bf09afc4e306af35af61ee694a590e251eacc593afed1754b9c5e6b94df22ac")
        require(actual == expected or persons_suite, rel)
        if rel.endswith("/SKILL.md"):
            _, header, body = raw.decode("utf-8").split("---", 2)
            descr = next(i.partition(":")[2].strip().strip('"') for i in header.splitlines()
                         if i.startswith("description:"))
            docs[path.parent.name] = (descr, body.strip())
    return docs


def context(docs, code, *, version=CURRENT, vacation=False):
    core = CORE if "clayzor-delegation" in docs else ("architecture", "acceptance")
    current_forms = "clayzor-document-forms" in docs and not vacation
    if current_forms:
        core = (*core, "document-forms")
    parts = [
        f"Clayzor. Комплект {version}. Задачу и режим задаёт последнее поручение пользователя. "
        "Не возобновляй цели по handoff. Для проверки подключения без инструментов назови метку, "
        "встроенные навыки и их последние заголовки. Иначе метку не показывай.",
        "Найди корень по Clayzor.sln и .agents/skills. Соблюдай AGENTS.md корня и модулей. "
        "При смене задачи и восстановлении контекста уточни режим. Контекст не выдаёт разрешений. "
        "Автоматически читай применимые .agents/skills/<имя>/SKILL.md до действий. "
        "Goal начинает clayzor-goal, Review — clayzor-review. Затем архитектура, при переносе "
        "clayzor-legacy-audit, критерии приёмки, для правок clayzor-implementation, снова приёмка.",
        "Дополнительные навыки. Только описания."
    ]
    ui = "clayzor-ui-layout" in docs
    if ui:
        parts.append(f"UI v{version} проверен. После legacy-audit для UI читай ui-migration, "
                     "затем ui-layout, для редакторов editor-conventions, далее ui-validation. "
                     "ClayzorUiCheck.py не доказывает геометрию. Review без правок.")
    if vacation:
        parts.append("clayzor-document-forms — " + docs["clayzor-document-forms"][0])
    if "clayzor-editor-conventions" in docs:
        parts.append("clayzor-editor-conventions — " + docs["clayzor-editor-conventions"][0])
    for key in EXTRA + (UI_EXTRA if ui else ()):
        name = "clayzor-" + key
        parts.append(name + " — " + docs[name][0])
    for key in core:
        name = "clayzor-" + key
        parts.append("Встроен .agents/skills/" + name + "/SKILL.md\n" + docs[name][1])
    parts.append("Метка запуска Clayzor " + code)
    result = "\n\n".join(parts)
    require(len(result.encode("utf-8")) < 24000, "Размер контекста")
    return result


def session_context(root, code):
    try:
        docs = verified(root)
    except ValueError as current_error:
        if os.path.lexists(root / DOCUMENT_DIR):
            # Only SessionStart falls back. Installation and CLI checks still
            # require all current pins, including the seven references.
            for profile in ("ninth", "archive", "print", "signature", "family", "editor", "initial"):
                try:
                    return context(verified(root, sz_profile=profile), code)
                except (OSError, ValueError, RuntimeError):
                    pass
            try:
                return context(verified(root, eighth_documents=True), code)
            except (OSError, ValueError, RuntimeError):
                pass
            try:
                return context(verified(root, previous_documents=True), code)
            except (OSError, ValueError, RuntimeError):
                pass
            try:
                return context(verified(root, vacation=True), code, vacation=True)
            except (OSError, ValueError, RuntimeError):
                raise current_error
        # Другая рабочая копия может оставаться на полном предыдущем профиле.
        try:
            return context(verified(root, previous_table=True), code)
        except (OSError, ValueError, RuntimeError):
            pass
        if os.path.lexists(root / ".agents/skills/clayzor-ui-validation/SKILL.md"):
            for legacy in (False, True):
                try:
                    return context(verified(root, previous_editor=True, legacy=legacy, previous_table=True), code)
                except (OSError, ValueError, RuntimeError):
                    continue
        for version in (CURRENT, "1.1", "1"):
            try:
                try:
                    docs = verified(root, version=version, legacy=True)
                except ValueError:
                    docs = verified(root, version=version, legacy=True, previous_table=True)
            except (OSError, ValueError, RuntimeError):
                continue
            return context(docs, code, version=version)
        raise current_error
    return context(docs, code)


def hook(client):
    # No shell, Git, network or repository code execution in this path.
    payload = json.loads(sys.stdin.buffer.read(262144).decode("utf-8-sig"))
    if not isinstance(payload, dict) or payload.get("hook_event_name") != "SessionStart":
        return
    cwd = payload.get("cwd")
    if not isinstance(cwd, str) or not cwd:
        return
    root = project(Path(cwd))
    if root is None:
        return
    code = "CZ135-" + client.upper() + "-" + secrets.token_hex(4).upper()
    try:
        message = session_context(root, code)
        record = code
    except (OSError, ValueError, RuntimeError) as error:
        # Only disclose known relative paths, never OS messages or file contents.
        reason = str(error)
        allowed = set(PIN) | set(UI_PIN) | set(EDITOR_PIN) | set(DOCUMENT_PIN) | {DOCUMENT_DIR, EDITOR_DIR, "AGENTS.md", "AGENTS.override.md"}
        record = "MISMATCH " + (reason if reason in allowed else "validation")
        message = ("Проверка комплекта Clayzor не пройдена. Автозагрузка пропущена. "
                   "Сообщи об этом пользователю, следуй доступным правилам. Не заменяй файлы автоматически.")
    try:
        if STATE.is_dir() and STATE.resolve() == STATE:
            stamp = time.strftime("%Y-%m-%d %H:%M:%S")
            atomic(STATE / (client + ".last"), f"{stamp} {record}".encode())
    except OSError:
        pass
    out = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": message}}
    sys.stdout.buffer.write(json.dumps(out, ensure_ascii=False).encode("utf-8"))


def atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".cz135-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "hook" or sys.argv[2] not in CLIENTS:
        sys.exit("Expected hook kimi or hook codex")
    try:
        hook(sys.argv[2])
    except (OSError, ValueError, RuntimeError, AttributeError):
        # A profile-level hook must leave unrelated sessions alone.
        sys.exit(0)
