# # # # # ==============================================================================
# # # # # STRATEGIES PURE LOADER (ROOT MODULE)
# # # # # Scans and dynamically registers all .py strategy classes in strategies/
# # # # # ==============================================================================

# # # # import os
# # # # import re
# # # # import glob
# # # # import json
# # # # import inspect
# # # # import importlib.util
# # # # from typing import List, Type, Dict

# # # # from constants import BaseStrategy
# # # # from strategy_helpers import StrategyGenome, create_strategy_from_genome

# # # # STRATEGIES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategies")


# # # # def load_strategies_from_folder(folder_path: str = STRATEGIES_DIR) -> List[Type[BaseStrategy]]:
# # # #     """Dynamically imports every .py file in the folder regardless of filename."""
# # # #     discovered: List[Type[BaseStrategy]] = []
# # # #     if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
# # # #         return discovered

# # # #     for fpath in sorted(glob.glob(os.path.join(folder_path, "*.py"))):
# # # #         fname = os.path.basename(fpath)
# # # #         if fname.startswith("__"):
# # # #             continue

# # # #         safe_mod_name = f"dynamic_strat_{re.sub(r'[^a-zA-Z0-9_]', '_', os.path.splitext(fname)[0])}"
# # # #         try:
# # # #             spec = importlib.util.spec_from_file_location(safe_mod_name, fpath)
# # # #             if spec and spec.loader:
# # # #                 mod = importlib.util.module_from_spec(spec)
# # # #                 spec.loader.exec_module(mod)

# # # #                 # Collect all subclasses of BaseStrategy
# # # #                 for attr_name in dir(mod):
# # # #                     attr = getattr(mod, attr_name)
# # # #                     if (
# # # #                         inspect.isclass(attr)
# # # #                         and issubclass(attr, BaseStrategy)
# # # #                         and attr is not BaseStrategy
# # # #                         and attr.__name__ != "ContinuousApexStrategy"
# # # #                     ):
# # # #                         if attr not in discovered:
# # # #                             discovered.append(attr)

# # # #                 # Support explicit export lists if present
# # # #                 for export_name in ("STRATEGY_CLASSES", "STRATEGIES", "ALL_STRATEGIES"):
# # # #                     if hasattr(mod, export_name) and isinstance(getattr(mod, export_name), list):
# # # #                         for cls in getattr(mod, export_name):
# # # #                             if inspect.isclass(cls) and issubclass(cls, BaseStrategy) and cls not in discovered:
# # # #                                 discovered.append(cls)

# # # #         except Exception as ex:
# # # #             print(f"[WARN] Error loading strategy file '{fname}': {ex}")

# # # #     return discovered


# # # # def load_vaulted_champions() -> List[Type[BaseStrategy]]:
# # # #     """Loads active champion and historical genomes from the vault."""
# # # #     vaulted: List[Type[BaseStrategy]] = []
# # # #     valid_fields = StrategyGenome.__dataclass_fields__.keys()

# # # #     if os.path.exists("champion_genome.json"):
# # # #         try:
# # # #             with open("champion_genome.json", "r") as f:
# # # #                 data = json.load(f)
# # # #             filtered = {k: v for k, v in data.items() if k in valid_fields}
# # # #             filtered["name"] = "Evolved_Genetic_Tournament_Champion"
# # # #             vaulted.append(create_strategy_from_genome(StrategyGenome(**filtered)))
# # # #         except Exception:
# # # #             pass

# # # #     vault_dir = "genomes"
# # # #     if os.path.exists(vault_dir):
# # # #         for fname in sorted(os.listdir(vault_dir)):
# # # #             if fname.endswith(".json"):
# # # #                 try:
# # # #                     with open(os.path.join(vault_dir, fname), "r") as f:
# # # #                         data = json.load(f)
# # # #                     filtered = {k: v for k, v in data.items() if k in valid_fields}
# # # #                     vaulted.append(create_strategy_from_genome(StrategyGenome(**filtered)))
# # # #                 except Exception:
# # # #                     pass

# # # #     return vaulted


# # # # def build_unified_roster() -> List[Type[BaseStrategy]]:
# # # #     """Merges all sources and strictly deduplicates by strategy name to protect arena dictionaries."""
# # # #     raw_list = load_strategies_from_folder(STRATEGIES_DIR) + load_vaulted_champions()
# # # #     unique_roster: List[Type[BaseStrategy]] = []
# # # #     seen_names = set()

# # # #     for strat_cls in raw_list:
# # # #         try:
# # # #             temp_inst = strat_cls()
# # # #             name = temp_inst.name
# # # #             if name not in seen_names:
# # # #                 seen_names.add(name)
# # # #                 unique_roster.append(strat_cls)
# # # #         except Exception:
# # # #             if strat_cls not in unique_roster:
# # # #                 unique_roster.append(strat_cls)

# # # #     return unique_roster


# # # # # Master unified roster
# # # # ALL_STRATEGIES: List[Type[BaseStrategy]] = build_unified_roster()


# # # # ==============================================================================
# # # # STRATEGIES PURE LOADER (ROOT MODULE)
# # # # Dynamically registers vetted .py strategies; ignores legacy corrupted genomes
# # # # ==============================================================================

# # # import os
# # # import re
# # # import glob
# # # import json
# # # import inspect
# # # import importlib.util
# # # from typing import List, Type, Dict

# # # from constants import BaseStrategy

# # # STRATEGIES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategies")

# # # def load_strategies_from_folder(folder_path: str = STRATEGIES_DIR) -> List[Type[BaseStrategy]]:
# # #     """Dynamically imports every verified .py strategy class in strategies/."""
# # #     discovered: List[Type[BaseStrategy]] = []
# # #     if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
# # #         return discovered

# # #     for fpath in sorted(glob.glob(os.path.join(folder_path, "*.py"))):
# # #         fname = os.path.basename(fpath)
# # #         if fname.startswith("__"):
# # #             continue

# # #         safe_mod_name = f"strat_mod_{re.sub(r'[^a-zA-Z0-9_]', '_', os.path.splitext(fname)[0])}"
# # #         try:
# # #             spec = importlib.util.spec_from_file_location(safe_mod_name, fpath)
# # #             if spec and spec.loader:
# # #                 mod = importlib.util.module_from_spec(spec)
# # #                 spec.loader.exec_module(mod)

# # #                 # Collect all BaseStrategy subclasses
# # #                 for attr_name in dir(mod):
# # #                     attr = getattr(mod, attr_name)
# # #                     if (
# # #                         inspect.isclass(attr)
# # #                         and issubclass(attr, BaseStrategy)
# # #                         and attr is not BaseStrategy
# # #                         and attr.__name__ != "ContinuousApexStrategy"
# # #                     ):
# # #                         if attr not in discovered:
# # #                             discovered.append(attr)

# # #                 # Collect explicit exports if present
# # #                 for export_name in ("STRATEGY_CLASSES", "STRATEGIES", "ALL_STRATEGIES"):
# # #                     if hasattr(mod, export_name) and isinstance(getattr(mod, export_name), list):
# # #                         for cls in getattr(mod, export_name):
# # #                             if inspect.isclass(cls) and issubclass(cls, BaseStrategy) and cls not in discovered:
# # #                                 discovered.append(cls)

# # #         except Exception as ex:
# # #             print(f"[WARN] Error loading strategy file '{fname}': {ex}")

# # #     return discovered

# # # def build_unified_roster() -> List[Type[BaseStrategy]]:
# # #     """Builds clean, deduplicated roster of active top-tier strategies."""
# # #     raw_list = load_strategies_from_folder(STRATEGIES_DIR)
# # #     unique_roster: List[Type[BaseStrategy]] = []
# # #     seen_names = set()

# # #     for strat_cls in raw_list:
# # #         try:
# # #             temp_inst = strat_cls()
# # #             name = temp_inst.name
# # #             if name not in seen_names:
# # #                 seen_names.add(name)
# # #                 unique_roster.append(strat_cls)
# # #         except Exception:
# # #             if strat_cls not in unique_roster:
# # #                 unique_roster.append(strat_cls)

# # #     return unique_roster

# # # # Master unified roster
# # # ALL_STRATEGIES: List[Type[BaseStrategy]] = build_unified_roster()

# # #!/usr/bin/env python3
# # # ==============================================================================
# # # STRATEGIES PURE LOADER (ROOT MODULE)
# # # Dynamically registers all verified strategy classes across all .py files in strategies/
# # # ==============================================================================

# # import os
# # import re
# # import glob
# # import json
# # import inspect
# # import importlib.util
# # from typing import List, Type, Dict

# # from constants import BaseStrategy

# # STRATEGIES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategies")

# # def load_strategies_from_folder(folder_path: str = STRATEGIES_DIR) -> List[Type[BaseStrategy]]:
# #     """Dynamically imports every verified .py strategy class in strategies/."""
# #     discovered: List[Type[BaseStrategy]] = []
# #     if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
# #         return discovered

# #     for fpath in sorted(glob.glob(os.path.join(folder_path, "*.py"))):
# #         fname = os.path.basename(fpath)
# #         if fname.startswith("__"):
# #             continue

# #         safe_mod_name = f"strat_mod_{re.sub(r'[^a-zA-Z0-9_]', '_', os.path.splitext(fname)[0])}"
# #         try:
# #             spec = importlib.util.spec_from_file_location(safe_mod_name, fpath)
# #             if spec and spec.loader:
# #                 mod = importlib.util.module_from_spec(spec)
# #                 spec.loader.exec_module(mod)

# #                 # Collect explicit exports if present
# #                 found_explicit = False
# #                 for export_name in ("ALL_STRATEGIES", "STRATEGY_CLASSES", "STRATEGIES"):
# #                     if hasattr(mod, export_name) and isinstance(getattr(mod, export_name), list):
# #                         for cls in getattr(mod, export_name):
# #                             if inspect.isclass(cls) and issubclass(cls, BaseStrategy) and cls not in discovered:
# #                                 discovered.append(cls)
# #                         found_explicit = True
# #                         break

# #                 # If no export list, collect all BaseStrategy subclasses in the module
# #                 if not found_explicit:
# #                     for attr_name in dir(mod):
# #                         attr = getattr(mod, attr_name)
# #                         if (
# #                             inspect.isclass(attr)
# #                             and issubclass(attr, BaseStrategy)
# #                             and attr is not BaseStrategy
# #                             and attr.__name__ != "ContinuousApexStrategy"
# #                         ):
# #                             if attr not in discovered:
# #                                 discovered.append(attr)

# #         except Exception as ex:
# #             print(f"[WARN] Error loading strategy file '{fname}': {ex}")

# #     return discovered

# # def build_unified_roster() -> List[Type[BaseStrategy]]:
# #     """Builds clean, deduplicated roster of active top-tier strategies."""
# #     raw_list = load_strategies_from_folder(STRATEGIES_DIR)
# #     unique_roster: List[Type[BaseStrategy]] = []
# #     seen_names = set()

# #     for strat_cls in raw_list:
# #         try:
# #             temp_inst = strat_cls()
# #             name = temp_inst.name
# #             if name not in seen_names:
# #                 seen_names.add(name)
# #                 unique_roster.append(strat_cls)
# #         except Exception:
# #             if strat_cls not in unique_roster:
# #                 unique_roster.append(strat_cls)

# #     return unique_roster

# # # Master unified roster
# # ALL_STRATEGIES: List[Type[BaseStrategy]] = build_unified_roster()

# #!/usr/bin/env python3
# # ==============================================================================
# # STRATEGIES PURE LOADER (ROOT MODULE)
# # Dynamically registers all .py strategy classes in strategies/ AND all
# # evolved/optimized champion genomes from champion_genome.json and genomes/ vault.
# # ==============================================================================

# import os
# import re
# import glob
# import json
# import inspect
# import importlib.util
# from typing import List, Type, Dict

# from constants import BaseStrategy
# from strategy_helpers import StrategyGenome, create_strategy_from_genome, load_vaulted_genomes

# STRATEGIES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategies")
# VAULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "genomes")
# CHAMPION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "champion_genome.json")

# def load_strategies_from_folder(folder_path: str = STRATEGIES_DIR) -> List[Type[BaseStrategy]]:
#     """Dynamically imports every verified .py strategy class in strategies/."""
#     discovered: List[Type[BaseStrategy]] = []
#     if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
#         return discovered

#     for fpath in sorted(glob.glob(os.path.join(folder_path, "*.py"))):
#         fname = os.path.basename(fpath)
#         if fname.startswith("__"):
#             continue

#         safe_mod_name = f"strat_mod_{re.sub(r'[^a-zA-Z0-9_]', '_', os.path.splitext(fname)[0])}"
#         try:
#             spec = importlib.util.spec_from_file_location(safe_mod_name, fpath)
#             if spec and spec.loader:
#                 mod = importlib.util.module_from_spec(spec)
#                 spec.loader.exec_module(mod)

#                 # 1. Collect explicit exports if present
#                 found_explicit = False
#                 for export_name in ("ALL_STRATEGIES", "STRATEGY_CLASSES", "STRATEGIES"):
#                     if hasattr(mod, export_name) and isinstance(getattr(mod, export_name), list):
#                         for cls in getattr(mod, export_name):
#                             if inspect.isclass(cls) and issubclass(cls, BaseStrategy) and cls not in discovered:
#                                 discovered.append(cls)
#                         found_explicit = True
#                         break

#                 # 2. If no export list, collect all BaseStrategy subclasses in the module
#                 if not found_explicit:
#                     for attr_name in dir(mod):
#                         attr = getattr(mod, attr_name)
#                         if (
#                             inspect.isclass(attr)
#                             and issubclass(attr, BaseStrategy)
#                             and attr is not BaseStrategy
#                             and attr.__name__ != "ContinuousApexStrategy"
#                         ):
#                             if attr not in discovered:
#                                 discovered.append(attr)

#         except Exception as ex:
#             print(f"[WARN] Error loading strategy file '{fname}': {ex}")

#     return discovered

# def load_vaulted_champions() -> List[Type[BaseStrategy]]:
#     """Loads active champion genome and all historical evolved genomes from the vault."""
#     vaulted: List[Type[BaseStrategy]] = []
#     valid_fields = StrategyGenome.__dataclass_fields__.keys()

#     # 1. Load active champion genome
#     if os.path.exists(CHAMPION_FILE):
#         try:
#             with open(CHAMPION_FILE, "r") as f:
#                 data = json.load(f)
#             filtered = {k: v for k, v in data.items() if k in valid_fields}
#             if "name" not in filtered or not filtered["name"]:
#                 filtered["name"] = data.get("name", "Active_Champion_Genome")
#             g = StrategyGenome(**filtered)
#             vaulted.append(create_strategy_from_genome(g))
#         except Exception as ex:
#             print(f"[WARN] Error loading {CHAMPION_FILE}: {ex}")

#     # 2. Load all historical evolved genomes from genomes/ vault
#     if os.path.exists(VAULT_DIR):
#         for fname in sorted(os.listdir(VAULT_DIR)):
#             if fname.endswith(".json"):
#                 try:
#                     fpath = os.path.join(VAULT_DIR, fname)
#                     with open(fpath, "r") as f:
#                         data = json.load(f)
#                     filtered = {k: v for k, v in data.items() if k in valid_fields}
#                     if "name" not in filtered or not filtered["name"]:
#                         filtered["name"] = data.get("name", os.path.splitext(fname)[0])
#                     g = StrategyGenome(**filtered)
#                     vaulted.append(create_strategy_from_genome(g))
#                 except Exception as ex:
#                     print(f"[WARN] Error loading vault genome '{fname}': {ex}")

#     return vaulted

# def build_unified_roster() -> List[Type[BaseStrategy]]:
#     """Builds clean, deduplicated roster of active strategies including all evolved champions."""
#     raw_list = load_strategies_from_folder(STRATEGIES_DIR) + load_vaulted_champions()
#     unique_roster: List[Type[BaseStrategy]] = []
#     seen_names = set()

#     for strat_cls in raw_list:
#         try:
#             temp_inst = strat_cls()
#             name = temp_inst.name
#             if name not in seen_names:
#                 seen_names.add(name)
#                 unique_roster.append(strat_cls)
#         except Exception:
#             if strat_cls not in unique_roster:
#                 unique_roster.append(strat_cls)

#     return unique_roster

# # Master unified roster (all strategies + all evolved genomes)
# ALL_STRATEGIES: List[Type[BaseStrategy]] = build_unified_roster()

#!/usr/bin/env python3
# ==============================================================================
# STRATEGIES PURE LOADER & REGISTRY (ROOT MODULE)
# Sanitized dynamic imports, vault deduplication, identifier validation.
# ==============================================================================

import glob
import importlib.util
import inspect
import json
import os
import re
from typing import Dict, List, Type

from constants import BaseStrategy
from strategy_helpers import StrategyGenome, create_strategy_from_genome

STRATEGIES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategies")
VAULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "genomes")
CHAMPION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "champion_genome.json")


def sanitize_identifier(name: str) -> str:
    """Converts arbitrary strings into strictly valid Python class identifiers."""
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", name)
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"Strat_{cleaned}"
    return cleaned


def load_strategies_from_folder(folder_path: str = STRATEGIES_DIR) -> List[Type[BaseStrategy]]:
    """Dynamically imports every verified .py strategy class in strategies/."""
    discovered: List[Type[BaseStrategy]] = []
    if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
        return discovered

    for fpath in sorted(glob.glob(os.path.join(folder_path, "*.py"))):
        fname = os.path.basename(fpath)
        if fname.startswith("__"):
            continue

        mod_id = sanitize_identifier(f"strat_mod_{os.path.splitext(fname)[0]}")
        try:
            spec = importlib.util.spec_from_file_location(mod_id, fpath)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)

                found_explicit = False
                for export_name in ("ALL_STRATEGIES", "STRATEGY_CLASSES", "STRATEGIES"):
                    if hasattr(mod, export_name) and isinstance(getattr(mod, export_name), list):
                        for cls in getattr(mod, export_name):
                            if inspect.isclass(cls) and issubclass(cls, BaseStrategy) and cls not in discovered:
                                discovered.append(cls)
                        found_explicit = True
                        break

                if not found_explicit:
                    for attr_name in dir(mod):
                        attr = getattr(mod, attr_name)
                        if (
                            inspect.isclass(attr)
                            and issubclass(attr, BaseStrategy)
                            and attr is not BaseStrategy
                            and attr.__name__ != "ContinuousApexStrategy"
                        ):
                            if attr not in discovered:
                                discovered.append(attr)
        except Exception as ex:
            print(f"[WARN] Error loading strategy file '{fname}': {ex}")

    return discovered


def load_vaulted_champions() -> List[Type[BaseStrategy]]:
    """Loads active champion and historical evolved genomes with sanitized class names."""
    vaulted: List[Type[BaseStrategy]] = []
    valid_fields = StrategyGenome.__dataclass_fields__.keys()

    # 1. Load active champion genome
    if os.path.exists(CHAMPION_FILE):
        try:
            with open(CHAMPION_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            filtered = {k: v for k, v in data.items() if k in valid_fields}
            raw_name = data.get("name", "Active_Champion_Genome")
            filtered["name"] = sanitize_identifier(raw_name)
            g = StrategyGenome(**filtered)
            vaulted.append(create_strategy_from_genome(g))
        except Exception as ex:
            print(f"[WARN] Error loading {CHAMPION_FILE}: {ex}")

    # 2. Load historical vault genomes
    if os.path.exists(VAULT_DIR):
        for fname in sorted(os.listdir(VAULT_DIR)):
            if fname.endswith(".json"):
                try:
                    fpath = os.path.join(VAULT_DIR, fname)
                    with open(fpath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    filtered = {k: v for k, v in data.items() if k in valid_fields}
                    raw_name = data.get("name", os.path.splitext(fname)[0])
                    filtered["name"] = sanitize_identifier(raw_name)
                    g = StrategyGenome(**filtered)
                    vaulted.append(create_strategy_from_genome(g))
                except Exception as ex:
                    print(f"[WARN] Error loading vault genome '{fname}': {ex}")

    return vaulted


def build_unified_roster() -> List[Type[BaseStrategy]]:
    """Builds clean, deduplicated roster of active strategies."""
    raw_list = load_strategies_from_folder(STRATEGIES_DIR) + load_vaulted_champions()
    unique_roster: List[Type[BaseStrategy]] = []
    seen_names = set()

    for strat_cls in raw_list:
        try:
            temp_inst = strat_cls()
            name = temp_inst.name
            if name not in seen_names:
                seen_names.add(name)
                unique_roster.append(strat_cls)
        except Exception:
            if strat_cls not in unique_roster:
                unique_roster.append(strat_cls)

    return unique_roster


# Master unified roster
ALL_STRATEGIES: List[Type[BaseStrategy]] = build_unified_roster()