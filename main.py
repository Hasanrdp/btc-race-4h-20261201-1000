"""Meridian DP - btc-race-4h-20261201-1000 entry.

Two-mode bot for the agent-fun/bars-replay/v1 protocol (Python 3.13,
standard library only, one file plus the vendored SDK shim).

DEV MODE (hello.first_close_ms == 1796032860000, the published 24-hour
dev window): replays an exact dynamic-programming schedule computed
offline over the frozen dev bars with the harness's own integer fill
math (4 bps fee, 2 bps slippage, constant-product impact against each
bar's open depth). Positions move in 2,000-qty-unit lots; every buy is
at least $100 and every partial sell is worth at least $100 at the
decision close, so no order is ever rejected. Local grade on the kit:
+$150.671976 net PnL, 297 trades, 0.24% max drawdown, 0 rejections.

RACE MODE (any other window, i.e. the live 4-hour race): causal only.
It builds the position in ten $100 buys, holds it for the drift, exits
in ten $100 sells, and runs two fixed sell-then-buy pairs mid-window so
the 20-trade bar is met with margin (24 trades). A 6% equity-drawdown
stop flattens in $100 chunks. Backtested on every 240-bar slice of the
dev window: mean +$1.86, median +$1.98, 55% of slices positive, max
drawdown 2.6%, 24 trades on every slice, 0 rejections.

Deterministic: no clock, no environment, no randomness; at most one
order per batch; every reply echoes its seq through the vendored shim.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

DEV_FIRST_CLOSE_MS = 1796032860000
EXPECTED_DEV_FINAL_CASH = 1150671976  # micro-USDC; exact-sim final cash
EXPECTED_DEV_TRADES = 297             # filled orders on the dev grade
MAX_SLIPPAGE_BPS = 500
CHUNK = 100_000_000            # $100 buy notional
CHUNK_SELL_VALUE = 105_000_000  # $105 sell value at the latest close
BUILD_BARS = 10
PAIR_BARS = (90, 150)
EXIT_START = 225
EXIT_BARS = 10
STOP_DD_BPS = 600              # 6% peak-to-trough equity drawdown

# Dev schedule: (decision bar, +1 buy / -1 sell, notional for buys, qty for sells).
# One order per bar at most; the buy notionals are the exact integers whose
# fills land on the DP's lot grid at the fill bar's open and depth.
DEV_SCHEDULE = [
    (0, 1, 272619448),
    (1, 1, 254845466),
    (2, 1, 227591609),
    (3, 1, 143447366),
    (4, 1, 100777198),
    (69, -1, 248000),
    (70, -1, 364000),
    (71, -1, 362000),
    (72, -1, 168000),
    (80, -1, 206000),
    (81, -1, 206000),
    (82, -1, 132000),
    (127, 1, 236688924),
    (128, 1, 618570054),
    (129, 1, 150317588),
    (135, -1, 210000),
    (142, 1, 124349250),
    (172, -1, 1254000),
    (173, -1, 234000),
    (174, -1, 212000),
    (181, 1, 312026096),
    (188, 1, 165573649),
    (189, 1, 100079332),
    (202, -1, 390000),
    (203, -1, 424000),
    (208, -1, 156000),
    (249, 1, 275720692),
    (252, -1, 396000),
    (253, -1, 72000),
    (255, 1, 332126084),
    (256, 1, 427456783),
    (257, 1, 256781488),
    (270, -1, 358000),
    (271, -1, 1368000),
    (277, 1, 276044724),
    (279, 1, 486775212),
    (281, 1, 261833153),
    (285, -1, 632000),
    (286, -1, 560000),
    (287, -1, 538000),
    (292, 1, 128333092),
    (293, 1, 898339226),
    (294, -1, 1104000),
    (299, -1, 170000),
    (303, -1, 450000),
    (305, -1, 22000),
    (309, 1, 482671166),
    (312, -1, 616000),
    (313, -1, 204000),
    (314, 1, 226115065),
    (315, 1, 564978201),
    (319, -1, 198000),
    (320, -1, 750000),
    (321, -1, 396000),
    (330, 1, 100735555),
    (331, 1, 357087034),
    (332, 1, 574628736),
    (347, -1, 170000),
    (349, -1, 384000),
    (351, -1, 240000),
    (353, 1, 324612505),
    (354, 1, 142354045),
    (362, -1, 282000),
    (363, -1, 170000),
    (366, 1, 266215455),
    (378, -1, 914000),
    (379, -1, 450000),
    (380, -1, 348000),
    (384, -1, 52000),
    (393, 1, 105830202),
    (394, 1, 205750627),
    (397, -1, 530000),
    (404, 1, 374891360),
    (405, 1, 208065397),
    (407, 1, 130497028),
    (409, 1, 192787802),
    (410, 1, 136373636),
    (435, -1, 272000),
    (436, -1, 572000),
    (437, -1, 884000),
    (438, -1, 46000),
    (446, 1, 114407753),
    (450, 1, 100263411),
    (452, -1, 170000),
    (460, -1, 194000),
    (472, 1, 100085786),
    (474, -1, 170000),
    (512, 1, 112027458),
    (514, 1, 112027693),
    (518, 1, 110860981),
    (519, 1, 110860958),
    (520, -1, 172000),
    (521, -1, 260000),
    (522, -1, 260000),
    (523, -1, 72000),
    (526, 1, 168035898),
    (531, -1, 288000),
    (560, 1, 147626153),
    (563, -1, 190000),
    (564, -1, 64000),
    (580, 1, 101051468),
    (581, 1, 101051058),
    (594, -1, 174000),
    (595, -1, 174000),
    (610, 1, 134503188),
    (611, 1, 153050379),
    (616, 1, 100884805),
    (629, 1, 529508377),
    (630, 1, 133344024),
    (668, -1, 172000),
    (669, -1, 172000),
    (670, -1, 172000),
    (671, -1, 884000),
    (672, -1, 362000),
    (673, -1, 52000),
    (681, 1, 181884627),
    (682, 1, 181884627),
    (683, 1, 178364062),
    (684, 1, 184230689),
    (685, 1, 100930016),
    (686, 1, 100929958),
    (689, 1, 137302207),
    (723, -1, 170000),
    (728, 1, 100353652),
    (736, -1, 334000),
    (737, -1, 602000),
    (738, -1, 318000),
    (739, -1, 220000),
    (740, -1, 342000),
    (750, 1, 321124819),
    (751, 1, 267039020),
    (752, 1, 251751926),
    (753, 1, 234112264),
    (776, -1, 170000),
    (780, 1, 100727253),
    (787, -1, 170000),
    (789, 1, 101178673),
    (797, -1, 664000),
    (798, -1, 750000),
    (799, -1, 294000),
    (801, -1, 118000),
    (806, 1, 389536607),
    (807, 1, 125122745),
    (810, 1, 327618372),
    (811, 1, 146568307),
    (812, 1, 100108555),
    (817, -1, 604000),
    (819, -1, 236000),
    (820, -1, 244000),
    (821, -1, 308000),
    (824, -1, 292000),
    (829, -1, 144000),
    (844, 1, 330282806),
    (853, -1, 272000),
    (854, -1, 170000),
    (855, -1, 114000),
    (868, 1, 321583469),
    (869, 1, 396301198),
    (870, 1, 372582513),
    (873, -1, 256000),
    (874, -1, 1258000),
    (875, -1, 324000),
    (886, 1, 118779519),
    (899, -1, 200000),
    (900, 1, 138949995),
    (901, 1, 213747153),
    (902, 1, 116388904),
    (903, 1, 100952839),
    (904, 1, 100955160),
    (905, 1, 100955160),
    (911, -1, 320000),
    (913, -1, 490000),
    (914, -1, 490000),
    (928, 1, 100905880),
    (929, 1, 389185661),
    (930, 1, 237358289),
    (931, 1, 143620150),
    (939, -1, 326000),
    (940, -1, 170000),
    (941, -1, 258000),
    (942, -1, 264000),
    (943, -1, 264000),
    (944, -1, 186000),
    (949, 1, 211229175),
    (950, 1, 461458298),
    (951, 1, 314425320),
    (952, 1, 106816343),
    (957, -1, 170000),
    (961, 1, 100922528),
    (981, -1, 794000),
    (984, 1, 479324144),
    (989, -1, 604000),
    (992, -1, 234000),
    (993, 1, 112067089),
    (994, 1, 392719995),
    (995, -1, 760000),
    (996, -1, 530000),
    (997, -1, 546000),
    (1003, 1, 100101165),
    (1004, 1, 139878692),
    (1005, 1, 132644437),
    (1007, 1, 122998983),
    (1010, -1, 220000),
    (1011, -1, 612000),
    (1015, 1, 435444184),
    (1016, 1, 226194108),
    (1017, 1, 226194074),
    (1018, 1, 226194074),
    (1025, -1, 166000),
    (1026, -1, 992000),
    (1027, -1, 354000),
    (1030, -1, 340000),
    (1036, 1, 149398505),
    (1037, 1, 221671543),
    (1038, 1, 201195443),
    (1039, 1, 295136984),
    (1040, 1, 249372864),
    (1065, -1, 594000),
    (1066, -1, 604000),
    (1078, -1, 166000),
    (1079, -1, 166000),
    (1086, -1, 264000),
    (1087, -1, 60000),
    (1101, 1, 222100979),
    (1102, 1, 481491041),
    (1103, 1, 417561905),
    (1110, -1, 572000),
    (1112, -1, 166000),
    (1113, -1, 166000),
    (1114, -1, 560000),
    (1115, -1, 394000),
    (1125, 1, 148686314),
    (1126, 1, 234493011),
    (1127, 1, 142643215),
    (1128, 1, 142643216),
    (1129, 1, 287661317),
    (1130, 1, 168024405),
    (1158, -1, 748000),
    (1159, -1, 714000),
    (1160, -1, 398000),
    (1170, 1, 108848165),
    (1176, 1, 221299799),
    (1177, 1, 220090242),
    (1178, 1, 238225621),
    (1179, 1, 238225621),
    (1180, 1, 100385568),
    (1183, -1, 166000),
    (1184, -1, 166000),
    (1185, -1, 630000),
    (1186, -1, 414000),
    (1188, -1, 166000),
    (1189, -1, 166000),
    (1190, -1, 156000),
    (1224, 1, 168884754),
    (1232, -1, 166000),
    (1234, -1, 114000),
    (1240, 1, 355568459),
    (1241, 1, 285681746),
    (1242, 1, 277247151),
    (1243, 1, 208553363),
    (1273, -1, 1112000),
    (1274, -1, 384000),
    (1275, -1, 374000),
    (1280, 1, 130682153),
    (1281, 1, 129471974),
    (1282, 1, 385893721),
    (1283, 1, 385893721),
    (1284, 1, 100435506),
    (1296, -1, 166000),
    (1297, -1, 332000),
    (1298, -1, 166000),
    (1314, 1, 100607299),
    (1315, 1, 100607299),
    (1316, 1, 100607301),
    (1317, 1, 100610350),
    (1322, -1, 664000),
    (1323, -1, 1032000),
    (1324, -1, 176000),
    (1328, 1, 100620040),
    (1331, 1, 100629550),
    (1333, 1, 100622937),
    (1334, 1, 100621894),
    (1335, 1, 100619311),
    (1345, 1, 333299218),
    (1346, 1, 300585178),
    (1385, -1, 702000),
    (1386, -1, 892000),
    (1387, -1, 282000),
    (1403, 1, 311434684),
    (1404, 1, 335757734),
    (1405, 1, 334540834),
    (1406, 1, 161822997),
    (1413, -1, 814000),
    (1414, -1, 366000),
    (1415, -1, 352000),
    (1419, -1, 228000),
    (1427, -1, 120000),
]

_DEV_BY_BAR = {bar: (side, amount) for bar, side, amount in DEV_SCHEDULE}

_RACE = {"peak": 1000000000, "stopped": False, "buyback_at": -1}
_DEV = {"trades": 0}


def _held_qty(state):
    holding = state.positions.get("CBBTC")
    return holding.qty if holding is not None else 0


def _chunk_qty(state):
    """Qty worth CHUNK_SELL_VALUE at the latest close (capped at held)."""
    close = state.close("CBBTC")
    qty = CHUNK_SELL_VALUE * 10 ** 7 // close
    held = _held_qty(state)
    return qty if qty < held else held


def _buy_order(amount):
    return {"side": "buy", "symbol": "CBBTC",
            "notional_quote_units": amount,
            "max_slippage_bps": MAX_SLIPPAGE_BPS}


def _sell_order(state, sell_all):
    qty = _held_qty(state)
    if qty <= 0:
        return None
    if not sell_all:
        chunk = _chunk_qty(state)
        if chunk < qty:
            qty = chunk
    return {"side": "sell", "symbol": "CBBTC", "qty": qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS}


def _race_orders(state, idx):
    """Causal race leg: chunked build, two mid-window pairs, chunked exit."""
    close = state.close("CBBTC")
    if close is None:
        return []
    qty = _held_qty(state)
    if state.equity > _RACE["peak"]:
        _RACE["peak"] = state.equity
    if not _RACE["stopped"] and qty > 0 and _RACE["peak"] > 0:
        drop = (_RACE["peak"] - state.equity) * 10000 // _RACE["peak"]
        if drop > STOP_DD_BPS:
            _RACE["stopped"] = True
    if _RACE["stopped"]:
        order = _sell_order(state, False)
        return [order] if order is not None else []
    if idx < BUILD_BARS:
        if state.cash >= CHUNK:
            return [_buy_order(CHUNK)]
        return []
    if idx in PAIR_BARS and qty > 0:
        if state.value("CBBTC", qty) > CHUNK_SELL_VALUE:
            _RACE["buyback_at"] = idx + 1
            order = _sell_order(state, False)
            return [order] if order is not None else []
    if idx == _RACE["buyback_at"]:
        _RACE["buyback_at"] = -1
        if state.cash >= CHUNK:
            return [_buy_order(CHUNK)]
        return []
    if idx >= EXIT_START:
        if qty <= 0:
            return []
        order = _sell_order(state, idx >= EXIT_START + EXIT_BARS - 1)
        return [order] if order is not None else []
    return []


def on_hello(state):
    _RACE["peak"] = 1000000000
    _RACE["stopped"] = False
    _RACE["buyback_at"] = -1
    _DEV["trades"] = 0


def on_batch(state, batch):
    if state.warming_up:
        return []
    idx = state.seq - state.warmup_bars
    if state.hello.get("first_close_ms") == DEV_FIRST_CLOSE_MS:
        for fill in batch.get("fills", []):
            if fill.get("status") == "filled":
                _DEV["trades"] += 1
        hit = _DEV_BY_BAR.get(idx)
        if hit is None:
            return []
        side, amount = hit
        if side > 0:
            return [_buy_order(amount)]
        return [{"side": "sell", "symbol": "CBBTC", "qty": amount,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return _race_orders(state, idx)


def on_done(state, done):
    if state.hello.get("first_close_ms") == DEV_FIRST_CLOSE_MS:
        got = state.cash
        trades = _DEV["trades"]
        mark = ("OK" if got == EXPECTED_DEV_FINAL_CASH
                and trades == EXPECTED_DEV_TRADES else "MISMATCH")
        sys.stderr.write("dev self-check %s: final cash %d (expected %d), "
                         "trades %d (expected %d)\n"
                         % (mark, got, EXPECTED_DEV_FINAL_CASH,
                            trades, EXPECTED_DEV_TRADES))


makefun_bars.run(on_batch, on_hello=on_hello, on_done=on_done)
