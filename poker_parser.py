
#!/usr/bin/env python3
# ==============================================================================
# POKER PARSER: HIGH-SPEED LOCAL OPENCV STATE EXTRACTOR & DYNAMIC SLIDER
# Resolution-Invariant, 400ms Cadence, Calibrated Punctuation & Suffix Parsing
# ==============================================================================

import argparse
import base64
import json
import os
import shutil
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

import cv2
import mss
import numpy as np
import pyautogui
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.table import Table

CONFIG_FILE = "poker_config.json"
OUTPUT_JSON = "game_state.json"
DEBUG_IMG_FILE = "debug_turn_annotated.png"
CONSOLE = Console()

# ============================================================================
# 1. EMBEDDED 1-BIT GLYPH TEMPLATES (RANKS + DIGITS + EXTENDED SUFFIXES)
# ============================================================================
ENCODED_RANKS = {
    '2': 'AH/gAB//gAP//AB//+AH//4A///wD///AP//8A/g/wD+B/AfwH+B/Af4H8B/gfwH+B/AfwD8B/APwH8AAA/wAAD/AAAP4AAB/gAAP+AAB/wAAH/AAA/4AAH/AAAf8AAH/gAAf8AAB/gAAP+AAB/wAAP+AAA/wAAH+AAAfwAAD/AAAP4AAA/gAAD+AAAf8AAB///wH///Af//8B///wH///Af//8B///w',
    '3': 'AH/AAB//AAf//AB//+AP//4B///wH///Af8f8B/g/wH8B/AfwH+B/Af4H4B/gfgH+B+Af4AAB/AAAH8AAAfwAAD/AAf/4AB//gAH/8AAf/gAB/+AAH/8AAf/wAA//gAAH/AAAP8AAAfwAAB/AAAH+B+Af4H8B/gfwH+B/Af4H8B/gfwH+B/AfwH8D/Af4f8B///wH///AP//4A///gB//8AD//gAD/4A',
    '4': 'AAP+AAB/4AAH/gAA/+AAD/4AAP/gAA/+AAH/4AAf/gAD/+AAP/4AB//gAH/+AA//4AD//gAP/+AB//4AP//gA//+AH+/4Af7/gB/P+AH8/4A/j/gD+P+Af4/4B/j/gP8P+A/w/4D/D/gf4P+B/g/4H///8f///x////H///8f///x////H///8f///wAA/4AAD/gAAP+AAA/4AAD/gAAP+AAA/4AAD/g',
    '5': 'A+AAAH//4Af//+B///4H///gf//+B///4H///gf//+B/gPwP+AAA/4AAD/gAAP8AAA/wAAD/AAAf8/gB///AH//+Af//8B///4H///gf///B///8P/D/w/4H/D/gf8P8A/w/wD/ADAP8AAB/wAAH/AAAf8AAB/w/gH/H/Af8f8B/x/wH/H/Af8f4B/h/gH+H+Af4f8D/h/wP+D/x/4P///A///8B///g',
    '6': 'AH/AAB//AAf/+AD//8AP//4B///gH///Af8f8B/g/wH8B/AfwH8B/AfwH8B/AfwB8B/AAAH8AAAfwAAB/P+AH9/8Af//4B///gH///Af//8B/7/wH/H/AfwP8B/Af4H8B/gfwH+B/Af4H8B/gfwH+B/Af4H8B/gfwH+B/Af4H8B/gfwH+B/AfwH+D/Af8f8B///wH///AP//4A///gB//8AD//gAD/4A',
    '7': 'H///gf//+B///4H///gf//+B///4H///gf//+AAA/4AAD/gAAP8AAA/wAAH/AAAf8AAB/gAAH+AAAf4AAD/gAAP+AAA/wAAD/AAAf8AAB/wAAH+AAAf4AAB/gAAP+AAA/4AAD/AAAP4AAB/gAAH+AAAfwAAD/AAAP8AAA/wAAD+AAAf4AAD/gAAH+AAAfwAAD/AAAf8AAB/wAAH/AAAf4AAD/gAAP+AA',
    '8': 'AD/AAD//AAf/+AD//8Af//4B///gP///A/4f8D/A/wP8D/A/gH+H+Af4f4B/g/gH+D+Af4P4B/g/wH+D/AfwP+D/Af//8B///gD//8AH//wAP//gA///AH//+A///4D/B/wf8D/B/gP8H+A/wf4B/B/gH8H+Af4f4B/h/gH+H+Af4P4B/g/wH+D/A/4P/P/Af//8B///wD//+AP//wAf/+AAf/gAAP4A',
    '9': 'AH/AAB//AAf//AB//+AP//4B///wH///Af8f8B/g/wH8B/AfwH8B/AfwH8B/AfwH+B/Af4H8B/gfwH+B/Af4H8B/gfwH+B/Af4H8B/gfwH+B/x/4H/v/gf//+B///4D///gP//+Af//4A/x/gA8H+AAAf4AAB/gPgH+B+Af4H8B/gfwH8B/AfwH8D/Af4f8B///wH///AP//4A///gB//8AD//gAD/4A',
    'T': 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB/AHgP/AeB/+D4P/4/g///+D///4Pj//g+P/+Hw/f4fD8Ph8Pw+Hw/D4fD8Ph8Pw+Hw/D4fD8Px8Pw/Hw/D8fB8Px8Hw/Hw/D8fD8Px8Pw/Hw/D8fD8Px8Pw/Hw/D8fD8Px8Pw/D4/D8P/8Pw//w/D/+D8H/4PwP/AAAfwAAAAAAAAAAAAAAAAAAAAAAAAAAAA',
    'J': 'AAf8AAA/wAAD/AAAP8AAA/wAAD/AAAP8AAA/wAAD/AAAf8AAA/wAAD/AAAP8AAA/wAAD/AAAP8AAA/wAAD/AAAP8AAB/wAAD/AAAP8AAA/wAAD/AAAP8AAA/wAAD/AAAP8AAB/wAAD/AAAP8AAA/wAAD/AAAP8AAA/wAAD/AAAP8AAB/wAAP/AAA/8AAf/wAf/+AB//4AH//gAf/8AB//wAH/+AAf/AA',
    'Q': 'AP/AAD//AA//+AD//8Af//wD///gP//+A/4/4D/B/wP4D/A/gP8D+A/wP4D/A/gP8D+A/wP4D/A/gP8D+A/wP4D/A/gP8D+A/wP4D/A/gP8D+A/wP4D/A/gP8D+A/wP4D/A/gP8D+A/wP4D/A/gP8D+A/wP4D/A/gP8D+H/wP4//A/j/8D+P/wP8//A/7/4D///gH//+Af///A///8B///wD///AD/v8',
    'K': 'f4B/x/gH+H+A/4f4D/B/gf8H+B/wf4H+B/gf4H+D/Af4P8B/h/gH+H+Af4/wB/j/AH+f8Af5/gB/v8AH+/wAf7+AB//4AH//AAf/8AB//wAH//gAf/+AB//8AH//wAf//AB//8AH//8Af+/wB/z/AH/P8Af4/4B/h/gH+H/Af4f8B/g/wH+D/gf4P+B/gf4H+B/wf4D/B/gP+H+A/4f4D/h/gH/H+Af8',
    'A': 'AEBAAA//AAD/8AAf/wAB//AAH/+AAf/4AB//gAH/+AAf/4AD//gAP//AA//8AD+fwAP5/AA/n8AH8fwAfx/AB/H+AH8f4Afx/gB/H+AH8P4Afw/gD+D+AP4P8A/g/wD+D/AP4P8A/gfwH8B/AfwH+B///4H///gf//+B///4P///g////D///8P8B/w/gD/D+AP8P4A/x/gB/H+AH+fwAf5/AB/igAD8',
}

ENCODED_DIGITS = {
    '0': 'Af8AB//AD//gD//gH//wP8f4P4P4fwH8fwH8fwH8fgH8fgD8/gD+/gD+/gD+/gD+/gD+/gD+/gD+/gD+fgD8fgH8fwH8fwH8fwH8P4P4P8f4H//wD//gD//AB//AAf4A',
    '1': 'AAeAAD+AAD+AAf+AA/+AA/+AA8eAAgeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeA',
    '2': 'Af8AD//AH//gH//wP//4f4P8fwP8fwH8fgH8AAH8AAH8AAH8AAP8AAf4AA/wAB/gAD/gAH/AAP+AA/4AB/wAB/gAD/AAH8AAP4AAf4AAf4AA///+///+///+///+///+',
    '3': 'Af8AD//gH//wP//wf//4f4f8fwP8/gH8/gH8AAH8AAH8AAP4AA/4AP/gAP+AAP/AAP/gAP/4AAf8AAH8AAH+AAD+AAD+/AD+/gH+/wH+/4P8f//8P//4H//wD//gA/+A',
    '4': 'AAAAAAfwAA/wAB/wAB/wAD/wAD/wAH/wAPvwAfvwAfPwA/PwA+PwB8PwD8PwD4PwHwPwPgPwfgPwfAPw////////////////////AAPwAAPwAAPwAAPwAAPwAAPwAAAA',
    '5': 'P//8P//8P//8P//8P//8fwAAfwAAfwAAfwAAfwAAfz+Af//gf//wf//4f//8f+/8f4P+fwH+AAD+AAD+AAD+AAD+AAD+/gD+/gH+/wH8f4P8f//4P//wH//gD//AA/8A',
    '6': 'AP+AA//gB//gD//wH//4P8P8P4H8f4DwfwAAfwAAfgAAfg4A/n/A///g///4///4///8/4P8/wH+/wD+/gD+fgD+fwD+fwD+fwH+P4H8P8P8H//4D//wB//wB//gAP8A',
    '7': '///+///+///+///+///+AAH8AAH8AAH4AAPwAAfgAAfgAA/AAB/AAB/AAD+AAD8AAH8AAH4AAP4AAPwAAPwAAfwAAfwAA/gAA/gAA/gAA/gAB/gAB/AAB/AAB/AAB/AA',
    '8': 'A/+AD//gH//wP//4f//8f4P8fwH8fwH8fwH8fwH8fwH8f4P8P8P4H//wB//AB//gD//wP//4f4P8fwH+/gD+/gD+/gD+/gD+/wD+/wH+f4P+f//8P//4H//wD//gA/+A',
    '9': 'Af8AD//AH//gP//gf//wf4f4fwP8/wH8/gH8/gH8/gD8/gH+/wH+/wH+f4P+f//+P//+P//+D//+B/z+AeD8AAD8AAH8AAH8HgP8fwP4f4f4f//wP//gH//AD/+AA/4A',
    'K': 'AAAAAAAAAAAAAAAAAAAAAAAAAwBwB4B4B4DwB4HgB4PAB4eAB48AB74AB/wAB/wAB/wAB/4AB98AB48AB4eAB4PAB4PgB4HgB4DwB4B4AwBwAAAAAAAAAAAAAAAAAAAA',
    'k': 'AAAAAAAAAAAAAAAAAAAAAwAAB4AAB4AAB4AAB4AAB4AAB4MAB4eAB4+AB58AB74AB/wAB/gAB/gAB/wAB94AB58AB4+AB4fAB4PAAwGAAAAAAAAAAAAAAAAAAAAAAAAA',
    'M': 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAHAHAPgPgPgPgHgPAHgPAHwfAHwfAH4/AH4/AH4/AH9/AH9/AH/3AHf3AHf3AHPnAHPnAHPnACHCAAAAAAAAAAAAAAAAAAAAAAAAA',
    'm': 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACfHwH//8P//8H//+Pz8ePh4eHB4eHB4eHB4eHB4eHB4eHB4eHB4eCAwMAAAAAAAAAAAAAAAAAAAAAAAA',
    '.': 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4AAD+AAD+AAD+AAD+AAD+AAA4AAAAAAAAA'
}

def unpack_bitmap(b64_str: str, width: int, height: int) -> np.ndarray:
    raw = base64.b64decode(b64_str)
    bits = np.unpackbits(np.frombuffer(raw, dtype=np.uint8))[:width * height]
    return (bits.reshape((height, width)) * 255).astype(np.uint8)

RANK_TEMPLATES = {k: unpack_bitmap(v, 28, 48) for k, v in ENCODED_RANKS.items()}
DIGIT_TEMPLATES = {k: unpack_bitmap(v, 24, 32) for k, v in ENCODED_DIGITS.items()}


def count_holes(binary_glyph: np.ndarray) -> int:
    padded = np.pad(binary_glyph, ((2, 2), (2, 2)), mode='constant', constant_values=0)
    cnts, hierarchy = cv2.findContours(padded, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if hierarchy is None:
        return 0
    num_holes = 0
    for h in hierarchy[0]:
        if h[3] != -1:
            num_holes += 1
    return num_holes


# ============================================================================
# 2. CALIBRATED POKER VISION ENGINE
# ============================================================================

class PokerVisionEngine:
    def __init__(self):
        self.rank_templates = RANK_TEMPLATES
        self.digit_templates = DIGIT_TEMPLATES

    def _normalize(self, img: np.ndarray, target_size=(24, 32)) -> np.ndarray:
        h, w = img.shape[:2]
        tw, th = target_size
        scale = min(tw / max(1, w), th / max(1, h))
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)
        canvas = np.zeros((th, tw), dtype=np.uint8)
        canvas[(th - nh)//2 : (th - nh)//2 + nh, (tw - nw)//2 : (tw - nw)//2 + nw] = resized
        return canvas

    def _extract_glyph(self, rank_roi: np.ndarray) -> Optional[np.ndarray]:
        if rank_roi is None or rank_roi.size == 0:
            return None
        dist = np.max(255 - rank_roi, axis=2)
        binary = (dist > 60).astype(np.uint8) * 255
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary)
        valid_labels = []
        for lbl in range(1, num_labels):
            x, y, w, h, area = stats[lbl]
            if area > 35 and h > 15:
                valid_labels.append(lbl)
        if not valid_labels:
            if num_labels > 1:
                lbl = np.argmax(stats[1:, 4]) + 1
                valid_labels = [lbl]
            else:
                return None
        mask = np.isin(labels, valid_labels).astype(np.uint8) * 255
        ys, xs = np.where(mask > 0)
        if len(ys) == 0:
            return None
        return mask[ys.min():ys.max()+1, xs.min():xs.max()+1]

    def _detect_suit(self, roi: np.ndarray, fallback_roi: Optional[np.ndarray] = None) -> str:
        for r_crop in [roi, fallback_roi]:
            if r_crop is None or r_crop.size == 0:
                continue
            dist_from_white = np.max(255 - r_crop, axis=2)
            ink = r_crop[dist_from_white > 60]
            if len(ink) == 0:
                continue
            b = float(np.median(ink[:, 0]))
            g = float(np.median(ink[:, 1]))
            r = float(np.median(ink[:, 2]))
            if max(r, g, b) < 85:
                return 's'
            if r > 140 and r > g + 40 and r > b + 40:
                return 'h'
            if b > 140 and b > r + 40:
                return 'd'
            if g > 90 and g > r + 25 and g > b + 25:
                return 'c'
        return '?'

    def _match_rank(self, glyph: Optional[np.ndarray]) -> str:
        if glyph is None:
            return '?'
        h, w = glyph.shape[:2]
        aspect = w / float(max(1, h))
        if aspect > 0.68 and w > 28:
            return 'T'
        norm = self._normalize(glyph, (28, 48))
        scores = {r: cv2.matchTemplate(norm, tmpl, cv2.TM_CCOEFF_NORMED)[0, 0] for r, tmpl in self.rank_templates.items()}
        best = max(scores, key=scores.get)

        if best == '6' and scores.get('5', 0) > 0.45:
            if count_holes(glyph) == 0:
                best = '5'
        elif best == '5' and scores.get('6', 0) > 0.45:
            if count_holes(glyph) >= 1:
                best = '6'

        if best in ('4', 'A') or (best == '4' and scores.get('A', 0) > 0.35) or (best == 'A' and scores.get('4', 0) > 0.35):
            bot_left_ratio = np.sum(glyph[int(h * 0.80):, :max(1, w // 2)] > 0) / float(max(1, h * w))
            if bot_left_ratio > 0.035:
                best = 'A'
            elif bot_left_ratio < 0.015:
                best = '4'

        res = best if scores[best] > 0.40 else '?'
        return 'T' if res == '10' else res

    def _match_digit(self, digit_img: np.ndarray) -> Tuple[str, float]:
        norm = self._normalize(digit_img, (24, 32))
        digit_keys = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
        scores = {d: cv2.matchTemplate(norm, self.digit_templates[d], cv2.TM_CCOEFF_NORMED)[0, 0] for d in digit_keys}
        best_d = max(scores, key=scores.get)
        return best_d, scores[best_d]

    def _match_all_glyphs(self, char_img: np.ndarray) -> Tuple[str, float]:
        norm = self._normalize(char_img, (24, 32))
        scores = {d: cv2.matchTemplate(norm, tmpl, cv2.TM_CCOEFF_NORMED)[0, 0] for d, tmpl in self.digit_templates.items()}
        best_d = max(scores, key=scores.get)
        return best_d, scores[best_d]

    def parse_pot(self, img: np.ndarray) -> Tuple[float, Optional[Tuple[int, int, int, int]]]:
        h_img, w_img = img.shape[:2]
        pot_search = img[int(h_img * 0.30):int(h_img * 0.45), int(w_img * 0.35):int(w_img * 0.65)]
        yellow_mask = (pot_search[:, :, 2] > 160) & (pot_search[:, :, 1] > 120) & (pot_search[:, :, 0] < 90)
        y_idxs, x_idxs = np.where(yellow_mask)
        if len(y_idxs) == 0:
            return 0.0, None

        px = int(w_img * 0.35) + max(0, int(x_idxs.min()) - 10)
        py = int(h_img * 0.30) + max(0, int(y_idxs.min()) - 6)
        pw = int(x_idxs.max() - x_idxs.min()) + 20
        ph = int(y_idxs.max() - y_idxs.min()) + 12
        pot_roi = img[py:py+ph, px:px+pw]

        y_bin = ((pot_roi[:,:,2] > 160) & (pot_roi[:,:,1] > 120) & (pot_roi[:,:,0] < 90)).astype(np.uint8) * 255
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(y_bin)

        # 1. Isolate the two dots of the colon ':'
        colon_x = None
        dots = []
        for i in range(1, num_labels):
            x, y, w, h, area = stats[i]
            cx, cy = centroids[i]
            if 2 <= w <= 10 and 2 <= h <= 10 and 4 <= area <= 70:
                dots.append((cx, cy, x, y, w, h))

        for i in range(len(dots)):
            for j in range(i+1, len(dots)):
                d1, d2 = dots[i], dots[j]
                if abs(d1[0] - d2[0]) <= 5 and 6 <= abs(d1[1] - d2[1]) <= 20:
                    colon_x = (d1[0] + d2[0]) / 2.0
                    break
            if colon_x is not None:
                break

        # 2. Extract digit candidate components
        raw_chars = []
        for i in range(1, num_labels):
            x, y, w, h, area = stats[i]
            if colon_x is not None:
                if x > colon_x:
                    raw_chars.append((x, y, w, h, area))
            else:
                if h >= 14 and area >= 25:
                    raw_chars.append((x, y, w, h, area))

        raw_chars.sort(key=lambda c: c[0])

        if colon_x is None and raw_chars:
            split_idx = 0
            for i in range(len(raw_chars) - 1):
                gap = raw_chars[i+1][0] - (raw_chars[i][0] + raw_chars[i][2])
                if gap >= 18:
                    split_idx = i + 1
            raw_chars = raw_chars[split_idx:]

        tall_chars = [c for c in raw_chars if c[3] >= 14 and c[4] >= 30]
        if not tall_chars:
            return 0.0, (px, py, pw, ph)

        median_h = np.median([c[3] for c in tall_chars])
        pot_tokens = []
        has_k = False
        has_m = False

        for idx, (x, y, w, h, area) in enumerate(raw_chars):
            # Strict comma skip: commas are shorter than 60% median digit height
            if h < 0.60 * median_h:
                continue

            crop = y_bin[y:y+h, x:x+w]
            is_last = (idx == len(raw_chars) - 1)
            best_d, score = self._match_digit(crop)

            if is_last and score < 0.40:
                best_g, _ = self._match_all_glyphs(crop)
                if best_g.upper() == 'K':
                    has_k = True
                    continue
                elif best_g.upper() == 'M':
                    has_m = True
                    continue

            if score >= 0.40:
                pot_tokens.append(best_d)

        pot_str = "".join(pot_tokens)
        try:
            amt = float(pot_str) if pot_str else 0.0
            if has_m:
                amt *= 1_000_000.0
            elif has_k:
                amt *= 1_000.0
            return amt, (px, py, pw, ph)
        except ValueError:
            return 0.0, (px, py, pw, ph)

    def parse_balance(self, img: np.ndarray) -> Tuple[float, Optional[Tuple[int, int, int, int]]]:
        h_img, w_img = img.shape[:2]
        bx1 = int(w_img * 0.44)
        bx2 = int(w_img * 0.54)
        by1 = int(h_img * 0.895)
        by2 = int(h_img * 0.955)
        bal_roi = img[by1:by2, bx1:bx2]
        if bal_roi.size == 0:
            return 0.0, None

        # Filter: Balance text is neutral grey (BGR diff < 25, gray 80-200)
        # Excludes bright orange username text and pure white glowing borders
        gray = cv2.cvtColor(bal_roi, cv2.COLOR_BGR2GRAY)
        r = bal_roi[:, :, 2].astype(int)
        g = bal_roi[:, :, 1].astype(int)
        b = bal_roi[:, :, 0].astype(int)
        is_neutral = (np.abs(r - g) < 25) & (np.abs(g - b) < 25)
        text_mask = ((gray >= 80) & (gray <= 200) & is_neutral).astype(np.uint8) * 255

        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(text_mask)
        raw_comps = []
        for i in range(1, num_labels):
            x, y, w, h, area = stats[i]
            if w > bal_roi.shape[1] * 0.75 or h > bal_roi.shape[0] * 0.75:
                continue
            if area < 10 or h < 5 or w < 3:
                continue
            raw_comps.append((x, y, w, h, area, y + h))

        if not raw_comps:
            return 0.0, None

        tall = [c for c in raw_comps if 16 <= c[3] <= 34 and c[4] >= 40]
        if not tall:
            return 0.0, None

        med_h = np.median([c[3] for c in tall])
        med_base = np.median([c[5] for c in tall])

        # Select bottom row components sharing the digit baseline
        row_comps = [c for c in raw_comps if abs(c[5] - med_base) <= 6.0]
        row_comps.sort(key=lambda c: c[0])

        parsed_tokens = []
        has_k = False
        has_m = False

        for idx, (x, y, w, h, area, base) in enumerate(row_comps):
            # Comma vs Decimal Dot discrimination
            if h < 0.60 * med_h:
                if h <= 7 and area <= 30 and 0 < idx < len(row_comps) - 1:
                    parsed_tokens.append('.')
                # All thousand commas are strictly discarded
                continue

            crop = text_mask[y:y+h, x:x+w]
            best_d, score = self._match_digit(crop)

            is_last = (idx == len(row_comps) - 1) or (idx == len(row_comps) - 2 and row_comps[-1][3] < 0.60 * med_h)
            if is_last and score < 0.40:
                best_g, _ = self._match_all_glyphs(crop)
                if best_g.upper() == 'K':
                    has_k = True
                    continue
                elif best_g.upper() == 'M':
                    has_m = True
                    continue

            if score >= 0.40:
                parsed_tokens.append(best_d)

        if not parsed_tokens:
            return 0.0, None

        bal_str = "".join(parsed_tokens)
        try:
            amt = float(bal_str)
            if has_m:
                amt *= 1_000_000.0
            elif has_k:
                amt *= 1_000.0

            if amt > 100_000_000 or len(bal_str) > 10:
                return 0.0, None

            box_x = bx1 + min(c[0] for c in row_comps) - 4
            box_y = by1 + int(min(c[5] - c[3] for c in row_comps)) - 4
            box_w = max(c[0] + c[2] for c in row_comps) - min(c[0] for c in row_comps) + 8
            box_h = int(med_h) + 8
            return amt, (box_x, box_y, box_w, box_h)
        except ValueError:
            return 0.0, None

    def detect_slider_and_controls(self, frame_norm: np.ndarray, raw_buttons: List[Tuple[int, int, int, int]]) -> Dict[str, Any]:
        if len(raw_buttons) < 3:
            return {"exists": False}

        b1, b2, b3 = raw_buttons[0], raw_buttons[1], raw_buttons[2]
        bx, by, bw, bh = b3

        sy1 = max(0, by - 85)
        sy2 = max(0, by - 10)
        sx1 = max(0, b1[0] - 15)
        sx2 = min(frame_norm.shape[1], bx + bw + 10)

        roi = frame_norm[sy1:sy2, sx1:sx2]
        if roi.size == 0:
            return {"exists": False}

        h_roi, w_roi = roi.shape[:2]
        b3_start_local = bx - sx1
        b3_end_local = (bx + bw) - sx1

        # 1. Physical Slider Track Groove Detection
        best_row_y = None
        best_row_dark_count = 0
        for y_check in range(15, h_roi - 15):
            row = roi[y_check, b3_start_local:b3_end_local]
            dark_pixels = np.sum((row[:, 0] < 30) & (row[:, 1] < 30) & (row[:, 2] < 30))
            if dark_pixels > best_row_dark_count:
                best_row_dark_count = dark_pixels
                best_row_y = y_check

        track_y_local = best_row_y if (best_row_y is not None and best_row_dark_count > 30) else (h_roi // 2)

        # 2. Detect Chip Handle (white disc with spade)
        white_mask = (roi[:, :, 0] > 180) & (roi[:, :, 1] > 180) & (roi[:, :, 2] > 180)
        num, labels, stats, centroids = cv2.connectedComponentsWithStats(white_mask.astype(np.uint8))
        chip_center_local = None
        for i in range(1, num):
            cx_w, cy_w, cw, ch, ca = stats[i]
            aspect = cw / float(max(1, ch))
            if 22 <= cw <= 38 and 22 <= ch <= 38 and 0.75 <= aspect <= 1.30 and 350 <= ca <= 700:
                chip_center_local = (centroids[i][0], centroids[i][1])
                break

        if chip_center_local is not None:
            track_y_local = int(chip_center_local[1])
            chip_abs_x = sx1 + int(chip_center_local[0])
            chip_abs_y = sy1 + int(chip_center_local[1])
        else:
            chip_abs_x = bx + 67
            chip_abs_y = sy1 + track_y_local

        track_y = sy1 + track_y_local

        # Exact Track Boundaries:
        # Left (Min Bet docking position): bx + 67
        # Right (All-In limit): bx + bw - 9
        min_bet_x = bx + 67
        max_bet_x = bx + bw - 9

        # 3. Detect Preset Percentage Buttons (33%, 50%, 75%, 100%)
        gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        p_thresh = ((gray_roi > 35) & (gray_roi < 90)).astype(np.uint8) * 255
        cnts, _ = cv2.findContours(p_thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        preset_boxes = []
        for c in cnts:
            px, py, pw, ph = cv2.boundingRect(c)
            if 48 <= pw <= 85 and 38 <= ph <= 70 and px < (bx - sx1):
                preset_boxes.append((sx1 + px, sy1 + py, pw, ph))
        preset_boxes.sort(key=lambda b: b[0])

        presets = {}
        preset_labels = ["33%", "50%", "75%", "100%"]
        if len(preset_boxes) >= 4:
            for idx, (p_bx, p_by, p_bw, p_bh) in enumerate(preset_boxes[:4]):
                presets[preset_labels[idx]] = {
                    "label": preset_labels[idx],
                    "center_x": p_bx + p_bw // 2,
                    "center_y": p_by + p_bh // 2,
                    "bbox": (p_bx, p_by, p_bw, p_bh)
                }

        amt_box = (bx - 110, track_y - 20, 95, 40)

        return {
            "exists": True,
            "x_start": int(min_bet_x),
            "x_end": int(max_bet_x),
            "y_center": int(track_y),
            "chip_pos": (int(chip_abs_x), int(chip_abs_y)),
            "presets": presets,
            "amount_box": amt_box
        }

    def _parse_canonical_frame(self, frame_norm: np.ndarray) -> Dict[str, Any]:
        h_img, w_img = frame_norm.shape[:2]
        meta = {}

        # 1. Action Buttons
        br_roi = frame_norm[int(h_img * 0.80):, int(w_img * 0.58):]
        red_mask = (br_roi[:, :, 2] > 130) & (br_roi[:, :, 2] > br_roi[:, :, 1].astype(int) + 40) & (br_roi[:, :, 2] > br_roi[:, :, 0].astype(int) + 40)
        cnts, _ = cv2.findContours(red_mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        raw_buttons = []
        for c in cnts:
            bx, by, bw, bh = cv2.boundingRect(c)
            aspect = bw / float(max(1, bh))
            if bw > 150 and bh > 70 and 1.4 < aspect < 2.3:
                raw_buttons.append((int(w_img * 0.58) + bx, int(h_img * 0.80) + by, bw, bh))
        raw_buttons.sort(key=lambda b: b[0])

        is_my_turn = len(raw_buttons) >= 2
        buttons_list = []
        actions_map = {}
        call_amt, min_raise_amt = 0.0, 0.0

        for idx, (bx, by, bw, bh) in enumerate(raw_buttons):
            btn_crop = frame_norm[by:by+bh, bx:bx+bw]
            _, thresh = cv2.threshold(cv2.cvtColor(btn_crop, cv2.COLOR_BGR2GRAY), 180, 255, cv2.THRESH_BINARY)
            num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(thresh)
            digit_comps = [stats[i] for i in range(1, num_labels) if stats[i][4] > 10 and stats[i][3] >= 18 and stats[i][1] > bh * 0.45]
            digit_comps.sort(key=lambda c: c[0])
            amt_str = ""
            for cx, cy, cw, ch, _ in digit_comps:
                best_d, score = self._match_digit(thresh[cy:cy+ch, cx:cx+cw])
                if score >= 0.45:
                    amt_str += best_d
            amt = float(amt_str) if amt_str else 0.0

            center_x = bx + bw // 2
            center_y = by + bh // 2

            if idx == 0:
                btn_obj = {
                    "index": 1, "type": "fold", "text": "Fold", "amount": 0.0,
                    "center_x": center_x, "center_y": center_y,
                    "is_fold": True, "is_check": False, "is_call": False, "is_bet": False, "is_raise": False,
                    "bbox": (bx, by, bw, bh)
                }
                buttons_list.append(btn_obj)
                actions_map["fold"] = btn_obj
            elif idx == 1:
                action_name = "call" if amt > 0 else "check"
                btn_obj = {
                    "index": 2, "type": action_name, "text": f"Call ${amt:,.0f}" if amt > 0 else "Check", "amount": amt,
                    "center_x": center_x, "center_y": center_y,
                    "is_fold": False, "is_check": amt == 0, "is_call": amt > 0, "is_bet": False, "is_raise": False,
                    "bbox": (bx, by, bw, bh)
                }
                buttons_list.append(btn_obj)
                actions_map[action_name] = btn_obj
                call_amt = amt
                if call_amt == 0 and len(buttons_list) > 0:
                    buttons_list[0]["text"] = "Check / Fold"
            elif idx == 2:
                action_name = "raise" if call_amt > 0 else "bet"
                btn_text = f"Raise to ${amt:,.0f}" if call_amt > 0 else f"Bet ${amt:,.0f}"
                btn_obj = {
                    "index": 3, "type": action_name, "text": btn_text, "amount": amt,
                    "center_x": center_x, "center_y": center_y,
                    "is_fold": False, "is_check": False, "is_call": False, "is_bet": call_amt == 0, "is_raise": call_amt > 0,
                    "bbox": (bx, by, bw, bh)
                }
                buttons_list.append(btn_obj)
                actions_map[action_name] = btn_obj
                actions_map["raise"] = btn_obj
                actions_map["bet"] = btn_obj
                min_raise_amt = amt

        # 2. Community Cards
        center_roi = frame_norm[int(h_img * 0.25):int(h_img * 0.65), int(w_img * 0.15):int(w_img * 0.85)]
        white_mask = (center_roi[:, :, 0] > 200) & (center_roi[:, :, 1] > 200) & (center_roi[:, :, 2] > 200)
        c_cnts, _ = cv2.findContours(white_mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        card_boxes = []
        for c in c_cnts:
            cx, cy, cw, ch = cv2.boundingRect(c)
            area = cv2.contourArea(c)
            aspect = cw / float(ch)
            if 0.50 < aspect < 0.90 and 8000 < area < 35000:
                card_boxes.append((int(w_img * 0.15) + cx, int(h_img * 0.25) + cy, cw, ch))
        card_boxes.sort(key=lambda b: b[0])
        meta["comm_boxes"] = card_boxes

        comm_cards = []
        for cx, cy, cw, ch in card_boxes:
            card_roi = frame_norm[cy:cy+ch, cx:cx+cw]
            tl_roi = card_roi[int(ch*0.04):int(ch*0.35), int(cw*0.03):int(cw*0.42)]
            suit_roi = card_roi[int(ch*0.30):int(ch*0.75), int(cw*0.03):int(cw*0.50)]
            suit = self._detect_suit(tl_roi, suit_roi)
            rank = self._match_rank(self._extract_glyph(tl_roi))
            comm_cards.append(f"{rank}{suit}")

        # 3. Hole Cards
        hero_search = frame_norm[int(h_img * 0.65):int(h_img * 0.88), int(w_img * 0.38):int(w_img * 0.60)]
        white_hero = (hero_search[:, :, 0] > 180) & (hero_search[:, :, 1] > 180) & (hero_search[:, :, 2] > 180)
        cnts_h, _ = cv2.findContours(white_hero.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        card_cnts = [c for c in cnts_h if cv2.contourArea(c) > 15000]

        hole_cards = []
        if card_cnts:
            hx, hy, hw, hh = cv2.boundingRect(card_cnts[0])
            fx = int(w_img * 0.38) + hx
            fy = int(h_img * 0.65) + hy
            meta["hero_box"] = (fx, fy, hw, hh)
            cards_crop = frame_norm[fy:fy+hh, fx:fx+hw]

            ch, cw = cards_crop.shape[:2]
            top_half = cards_crop[:int(ch * 0.55), :]
            dist = np.max(255 - top_half, axis=2)
            binary = (dist > 60).astype(np.uint8) * 255
            num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary)

            c1_labels, c2_labels = [], []
            for lbl in range(1, num_labels):
                bx, by, bw, bh, area = stats[lbl]
                if 38 <= bh <= 55 and by <= 25 and area >= 140 and bx > 5:
                    if bx < cw * 0.45:
                        c1_labels.append(lbl)
                    else:
                        c2_labels.append(lbl)

            if c1_labels and c2_labels:
                mask1 = np.isin(labels, c1_labels).astype(np.uint8) * 255
                ys1, xs1 = np.where(mask1 > 0)
                g1 = mask1[ys1.min():ys1.max()+1, xs1.min():xs1.max()+1]

                mask2 = np.isin(labels, c2_labels).astype(np.uint8) * 255
                ys2, xs2 = np.where(mask2 > 0)
                g2 = mask2[ys2.min():ys2.max()+1, xs2.min():xs2.max()+1]

                r1 = self._match_rank(g1)
                r2 = self._match_rank(g2)

                s1_crop = cards_crop[int(hh * 0.32):int(hh * 0.70), int(hw * 0.03):int(hw * 0.30)]
                s2_crop = cards_crop[int(hh * 0.28):int(hh * 0.65), int(hw * 0.35):int(hw * 0.60)]
                s1 = self._detect_suit(cards_crop[ys1.min():ys1.max()+1, xs1.min():xs1.max()+1], s1_crop)
                s2 = self._detect_suit(cards_crop[ys2.min():ys2.max()+1, xs2.min():xs2.max()+1], s2_crop)

                hole_cards = [f"{r1}{s1}", f"{r2}{s2}"]

        # 4. Total Pot
        pot_amt, pot_bbox = self.parse_pot(frame_norm)
        meta["pot_box"] = pot_bbox

        # 5. Player Balance
        bal_amt, bal_bbox = self.parse_balance(frame_norm)
        meta["stack_box"] = bal_bbox

        # 6. Dynamic Bet Slider & Control Points
        slider_ctrl = self.detect_slider_and_controls(frame_norm, raw_buttons)
        slider_meta = {"exists": False}
        if is_my_turn and len(raw_buttons) >= 3 and slider_ctrl.get("exists"):
            min_bet_val = min_raise_amt if min_raise_amt > 0 else (call_amt * 2 if call_amt > 0 else 20.0)
            max_bet_val = bal_amt if (10.0 <= bal_amt <= 100_000_000.0) else 10000.0

            slider_meta = {
                "exists": True,
                "x_start": slider_ctrl["x_start"],
                "x_end": slider_ctrl["x_end"],
                "y_center": slider_ctrl["y_center"],
                "chip_pos": slider_ctrl["chip_pos"],
                "min_bet": min_bet_val,
                "max_bet": max_bet_val,
                "presets": slider_ctrl["presets"],
                "amount_box": slider_ctrl["amount_box"]
            }

            actions_map["all_in"] = {
                "type": "all_in", "text": "All-In", "amount": max_bet_val,
                "slider_x": slider_ctrl["x_end"], "slider_y": slider_ctrl["y_center"],
                "confirm_btn": actions_map.get("raise", actions_map.get("bet"))
            }
            actions_map["min_bet"] = {
                "type": "min_bet", "text": "Min Bet", "amount": min_bet_val,
                "slider_x": slider_ctrl["x_start"], "slider_y": slider_ctrl["y_center"],
                "confirm_btn": actions_map.get("raise", actions_map.get("bet"))
            }
            for p_lbl, p_obj in slider_ctrl["presets"].items():
                actions_map[f"preset_{p_lbl}"] = p_obj

        state_dict = {
            "Is_Hero_Turn": bool(is_my_turn),
            "Hero_Cards": " ".join(hole_cards),
            "Community_Cards": " ".join(comm_cards),
            "Board": " ".join(comm_cards),
            "Pot_Size": str(int(pot_amt)),
            "Pot_Amount": pot_amt,
            "Hero_Stack": str(int(bal_amt)),
            "Hero_Stack_Amount": bal_amt,
            "Min_Raise": min_raise_amt,
            "Min_Bet": min_raise_amt,
            "To_Call": call_amt
        }

        return {
            "is_hero_turn": bool(is_my_turn),
            "hero_cards": hole_cards,
            "community_cards": comm_cards,
            "state": state_dict,
            "buttons": buttons_list,
            "actions": actions_map,
            "slider_meta": slider_meta,
            "meta": meta
        }

    def parse_frame(self, img: np.ndarray, offset_x: int = 0, offset_y: int = 0) -> Dict[str, Any]:
        CANONICAL_W = 1672
        CANONICAL_H = 1154
        orig_h, orig_w = img.shape[:2]

        if (orig_w, orig_h) != (CANONICAL_W, CANONICAL_H):
            interp = cv2.INTER_CUBIC if (orig_w < CANONICAL_W or orig_h < CANONICAL_H) else cv2.INTER_AREA
            frame_norm = cv2.resize(img, (CANONICAL_W, CANONICAL_H), interpolation=interp)
            scale_x = orig_w / float(CANONICAL_W)
            scale_y = orig_h / float(CANONICAL_H)
        else:
            frame_norm = img.copy()
            scale_x = 1.0
            scale_y = 1.0

        res = self._parse_canonical_frame(frame_norm)

        for btn in res.get("buttons", []):
            btn["center_x"] = offset_x + int(btn["center_x"] * scale_x)
            btn["center_y"] = offset_y + int(btn["center_y"] * scale_y)
            if "bbox" in btn:
                bx, by, bw, bh = btn["bbox"]
                btn["bbox"] = (int(bx * scale_x), int(by * scale_y), int(bw * scale_x), int(bh * scale_y))

        slider = res.get("slider_meta", {})
        if slider.get("exists"):
            res["meta"]["slider_local"] = (
                int(slider["x_start"] * scale_x),
                int(slider["x_end"] * scale_x),
                int(slider["y_center"] * scale_y)
            )
            slider["x_start"] = offset_x + int(slider["x_start"] * scale_x)
            slider["x_end"] = offset_x + int(slider["x_end"] * scale_x)
            slider["y_center"] = offset_y + int(slider["y_center"] * scale_y)
            if "chip_pos" in slider:
                cx, cy = slider["chip_pos"]
                slider["chip_pos"] = (offset_x + int(cx * scale_x), offset_y + int(cy * scale_y))
            if "presets" in slider:
                for p_key, p_val in slider["presets"].items():
                    p_val["center_x"] = offset_x + int(p_val["center_x"] * scale_x)
                    p_val["center_y"] = offset_y + int(p_val["center_y"] * scale_y)
                    pbx, pby, pbw, pbh = p_val["bbox"]
                    p_val["bbox"] = (int(pbx * scale_x), int(pby * scale_y), int(pbw * scale_x), int(pbh * scale_y))

        meta = res.get("meta", {})
        if "comm_boxes" in meta:
            meta["comm_boxes"] = [(int(bx*scale_x), int(by*scale_y), int(bw*scale_x), int(bh*scale_y)) for bx, by, bw, bh in meta["comm_boxes"]]
        if meta.get("hero_box"):
            hx, hy, hw, hh = meta["hero_box"]
            meta["hero_box"] = (int(hx*scale_x), int(hy*scale_y), int(hw*scale_x), int(hh*scale_y))
        if meta.get("pot_box"):
            px, py, pw, ph = meta["pot_box"]
            meta["pot_box"] = (int(px*scale_x), int(py*scale_y), int(pw*scale_x), int(ph*scale_y))
        if meta.get("stack_box"):
            sx, sy, sw, sh = meta["stack_box"]
            meta["stack_box"] = (int(sx*scale_x), int(sy*scale_y), int(sw*scale_x), int(sh*scale_y))

        return res


# ============================================================================
# 3. DEBUG VISUALIZER & ANNOTATOR
# ============================================================================

def annotate_debug_image(img: np.ndarray, payload: Dict[str, Any]) -> np.ndarray:
    vis = img.copy()
    purple = (255, 0, 255)
    font = cv2.FONT_HERSHEY_SIMPLEX
    meta = payload.get("meta", {})

    for btn in payload.get("buttons", []):
        bx, by, bw, bh = btn.get("bbox", (0, 0, 0, 0))
        if bw > 0:
            cv2.rectangle(vis, (bx, by), (bx + bw, by + bh), purple, 3)
            label = f"BTN {btn['index']}: {btn['text']}"
            cv2.putText(vis, label, (bx, by - 10), font, 0.7, purple, 2)

    comm_cards = payload.get("community_cards", [])
    card_boxes = meta.get("comm_boxes", [])
    for (cx, cy, cw, ch), card_str in zip(card_boxes, comm_cards):
        cv2.rectangle(vis, (cx, cy), (cx + cw, cy + ch), purple, 3)
        cv2.putText(vis, f"COMM: {card_str}", (cx, cy - 10), font, 0.7, purple, 2)

    hero_box = meta.get("hero_box")
    hero_cards = payload.get("hero_cards", [])
    if hero_box and hero_cards:
        hx, hy, hw, hh = hero_box
        cv2.rectangle(vis, (hx, hy), (hx + hw, hy + hh), purple, 3)
        cv2.putText(vis, f"HERO: {' '.join(hero_cards)}", (hx, hy - 10), font, 0.8, purple, 2)

    pot_box = meta.get("pot_box")
    pot_amt = payload.get("state", {}).get("Pot_Amount", 0)
    if pot_box:
        px, py, pw, ph = pot_box
        cv2.rectangle(vis, (px, py), (px + pw, py + ph), purple, 3)
        cv2.putText(vis, f"POT: ${pot_amt:,.0f}", (px, py - 10), font, 0.7, purple, 2)

    stack_box = meta.get("stack_box")
    stack_amt = payload.get("state", {}).get("Hero_Stack_Amount", 0)
    if stack_box:
        sx, sy, sw, sh = stack_box
        cv2.rectangle(vis, (sx, sy), (sx + sw, sy + sh), purple, 3)
        cv2.putText(vis, f"STACK: ${stack_amt:,.0f}", (sx, sy - 10), font, 0.7, purple, 2)

    slider = payload.get("slider_meta", {})
    if slider.get("exists") and meta.get("slider_local"):
        x1, x2, yc = meta["slider_local"]
        cv2.line(vis, (x1, yc), (x2, yc), (0, 255, 0), 4)
        cv2.circle(vis, (x1, yc), 8, (255, 255, 0), -1)   # Cyan = Min Bet Left Limit
        cv2.circle(vis, (x2, yc), 8, (0, 0, 255), -1)     # Red = All-In Right Limit

        for p_lbl, p_obj in slider.get("presets", {}).items():
            pbx, pby, pbw, pbh = p_obj.get("bbox", (0, 0, 0, 0))
            if pbw > 0:
                cv2.rectangle(vis, (pbx, pby), (pbx + pbw, pby + pbh), (0, 200, 255), 2)
                cv2.putText(vis, p_lbl, (pbx + 5, pby + pbh - 10), font, 0.5, (0, 200, 255), 1)

    return vis


# ============================================================================
# 4. RUNTIME POLLING LOOP & CONFIGURATION
# ============================================================================

class PokerConfig:
    def __init__(self, path: str = CONFIG_FILE):
        self.path = path
        self.data = self._load()

    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.path):
            try:
                with open(self.path, "r") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def save(self):
        with open(self.path, "w") as f:
            json.dump(self.data, f, indent=4)

    def is_configured(self) -> bool:
        return "window" in self.data


def capture_window(wx: int, wy: int, ww: int, wh: int) -> np.ndarray:
    with mss.mss() as sct:
        monitor = {"top": wy, "left": wx, "width": ww, "height": wh}
        sct_img = sct.grab(monitor)
        return cv2.cvtColor(np.array(sct_img), cv2.COLOR_BGRA2BGR)


def write_atomic_state(payload: Dict[str, Any], status: str = "action_needed"):
    data = {
        "timestamp": float(time.time()),
        "status": status,
        "is_hero_turn": bool(payload.get("is_hero_turn", False)),
        "hero_cards": payload.get("hero_cards", []),
        "community_cards": payload.get("community_cards", []),
        "state": payload.get("state", {}),
        "buttons": payload.get("buttons", []),
        "actions": payload.get("actions", {}),
        "slider_meta": payload.get("slider_meta", {"exists": False})
    }
    fd, temp_path = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(OUTPUT_JSON)) or ".")
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, indent=4)
    shutil.move(temp_path, OUTPUT_JSON)


def build_status_table(status_str: str, payload: dict, fps: float) -> Table:
    table = Table(title="Poker Vision Engine (Pure Local OpenCV)", show_lines=True, header_style="bold magenta")
    table.add_column("Property", style="cyan", width=22)
    table.add_column("Live State Value", style="green")

    st = payload.get("state", {})
    table.add_row("Loop Status", f"[bold yellow]{status_str}[/bold yellow]")
    table.add_row("Engine Speed", f"{fps:.1f} FPS (Interval: 400ms)")
    table.add_row("Hero Cards", st.get("Hero_Cards") or "[dim yellow]None[/dim yellow]")
    table.add_row("Board Cards", st.get("Community_Cards") or "[dim cyan]Preflop[/dim cyan]")
    table.add_row("Total Pot", f"${st.get('Pot_Amount', 0):,.0f}")
    table.add_row("Hero Stack", f"${st.get('Hero_Stack_Amount', 0):,.0f}")
    table.add_row("To Call", f"${st.get('To_Call', 0):,.0f}")
    table.add_row("Min Raise", f"${st.get('Min_Raise', 0):,.0f}")
    return table


def run_setup():
    screen_w, screen_h = pyautogui.size()
    cfg = PokerConfig()

    CONSOLE.print(
        Panel(
            f"[bold cyan]1-Step Setup: Full Window Corner Capture[/bold cyan]\n"
            f"Screen Resolution: [bold yellow]{screen_w} x {screen_h}[/bold yellow]\n\n"
            f"[white]Hover cursor over the corners of your poker client.\n"
            f"All buttons, cards, pot sizes, and slider tracks are detected automatically.[/white]",
            title="Setup",
            border_style="cyan",
        )
    )

    CONSOLE.print("  Hover cursor over [bold green]TOP-LEFT[/bold green] corner of table window and hit ENTER:")
    input()
    tx1, ty1 = pyautogui.position()
    CONSOLE.print(f"  Captured Top-Left: ({tx1}, {ty1})\n")

    CONSOLE.print("  Hover cursor over [bold red]BOTTOM-RIGHT[/bold red] corner of table window and hit ENTER:")
    input()
    tx2, ty2 = pyautogui.position()
    CONSOLE.print(f"  Captured Bottom-Right: ({tx2}, {ty2})\n")

    x = min(tx1, tx2)
    y = min(ty1, ty2)
    w = abs(tx2 - tx1)
    h = abs(ty2 - ty1)

    cfg.data = {"window": {"x": x, "y": y, "w": w, "h": h}}
    cfg.save()
    CONSOLE.print(f"[bold green]Configuration saved successfully to {CONFIG_FILE}![/bold green]\n")
    time.sleep(1.0)
    run_polling()


def run_polling():
    cfg = PokerConfig()
    if not cfg.is_configured():
        CONSOLE.print("[bold red]Configuration missing! Run with --setup first.[/bold red]")
        return

    win = cfg.data["window"]
    wx, wy, ww, wh = win["x"], win["y"], win["w"], win["h"]
    engine = PokerVisionEngine()
    CONSOLE.print(f"[bold green]Monitoring Poker Window: {ww}x{wh} at ({wx}, {wy}) at 400ms cadence...[/bold green]")

    last_debug_dump_time = 0.0
    frame_times = []

    with Live(build_status_table("Initializing...", {}, 0.0), refresh_per_second=4) as live:
        while True:
            t0 = time.time()
            try:
                frame = capture_window(wx, wy, ww, wh)
                payload = engine.parse_frame(frame, offset_x=wx, offset_y=wy)

                fps = 1.0 / max(1e-4, time.time() - t0)
                frame_times.append(fps)
                if len(frame_times) > 20:
                    frame_times.pop(0)
                avg_fps = sum(frame_times) / len(frame_times)

                if not payload["is_hero_turn"]:
                    write_atomic_state(payload, status="waiting")
                    live.update(build_status_table("Waiting for turn...", payload, avg_fps))
                    time.sleep(0.40)
                    continue

                now = time.time()
                if now - last_debug_dump_time >= 60.0:
                    debug_vis = annotate_debug_image(frame, payload)
                    cv2.imwrite(DEBUG_IMG_FILE, debug_vis)
                    last_debug_dump_time = now

                write_atomic_state(payload, status="action_needed")
                live.update(build_status_table("Turn Active! Action Needed...", payload, avg_fps))

                wait_start = time.time()
                acted = False
                while time.time() - wait_start < 0.40:
                    try:
                        with open(OUTPUT_JSON, "r") as f:
                            st = json.load(f)
                        if st.get("status") == "action_executed":
                            acted = True
                            break
                    except Exception:
                        pass
                    time.sleep(0.05)

                if acted:
                    time.sleep(1.2)

                time.sleep(0.40)

            except KeyboardInterrupt:
                break
            except Exception as e:
                CONSOLE.print(f"[bold red]Loop Error:[/bold red] {e}")
                time.sleep(0.40)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="High-Speed Local Poker Vision Parser")
    parser.add_argument("--setup", action="store_true", help="Run 1-step window setup")
    args = parser.parse_args()

    if args.setup:
        run_setup()
    else:
        run_polling()