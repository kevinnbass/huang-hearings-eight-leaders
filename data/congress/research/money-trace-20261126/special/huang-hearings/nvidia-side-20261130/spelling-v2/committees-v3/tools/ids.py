"""Committees added by round 3 (from lake linkage, committee master and transfer tables; see committees.tsv for sources)."""
OWN_ADDED = {  # the member's own (authorized, or a joint committee named for the member alone): every gift counts whole
    "C00693234": ("warren", "WARREN FOR PRESIDENT, INC.", "principal campaign committee, President (P00009621)"),
    "C00631861": ("warren", "ELIZABETH WARREN ACTION FUND", "joint fundraising committee named for her"),
    "C00329375": ("meeks", "MEEKS FOR CONGRESS", "authorized campaign committee (designation A)"),
    "C00706341": ("meeks", "MEEKS VICTORY FUND", "joint fundraising committee named for him (2020-24)"),
    "C00637900": ("moolenaar", "MOOLENAAR VICTORY FUND", "joint fundraising committee named for him (2020 cycle id)"),
    "C00720524": ("scott", "TIM SCOTT'S AMERICAN OPPORTUNITY", "joint fundraising committee named for him"),
}
SHARED = {  # joint committees shared with other candidates or party committees: only the share the member's own committee reports counts
    "C00493783": ("crawford", "FARM TRUST"), "C00694992": ("crawford", "SAM GRAVES LEADERSHIP FUND"),
    "C00759738": ("crawford", "RECONNECTING URBAN AND RURAL AMERICAN LIFE"), "C00834739": ("crawford;mast", "TRANSPORTATION TRUST FUND"),
    "C00685057": ("warren", "WOMEN ON THE ROAD 2018"), "C00835264": ("warren", "MASSACHUSETTS SENATE VICTORY 2024"),
    "C00879411": ("warren", "MASSACHUSETTS VICTORY 2024"),
    "C00781591": ("moolenaar", "BERGMAN MOOLENAAR LEADERSHIP COMMITTEE"), "C00841650": ("moolenaar", "HARSHBARGER MOOLENAAR VICTORY FUND"),
    "C00782631": ("moolenaar", "WESTERN MICHIGAN VICTORY FUND"),
    "C00728659": ("meeks", "WORKING TOGETHER JOINT COMMITTEE"), "C00780601": ("meeks", "COMMUNITIES UNITED FUND"),
    "C00669622": ("mast", "PROTECT THE HOUSE"), "C00695585": ("mast", "TAKE BACK THE HOUSE 2020"), "C00699447": ("mast", "ALL-AMERICAN VICTORY COMMITTEE"),
    "C00720367": ("mast", "PATRIOT DAY II 2020"), "C00732412": ("mast", "HOT ROD HAPPY HOUR"), "C00805788": ("mast", "TEAM VALOR"),
    "C00816108": ("mast", "HISPANIC LEADERSHIP TRUST PARTNERSHIP"),
    "C00718296": ("scott", "FRIENDS OF MITT JOINT FUNDRAISING COMMITTEE"), "C00770180": ("scott", "CORNYN VICTORY COMMITTEE"),
    "C00775379": ("scott", "2021 SENATORS CLASSIC COMMITTEE"), "C00780122": ("scott", "TAKE BACK THE SENATE"), "C00802876": ("scott", "TEAM MCCONNELL"),
    "C00808113": ("scott", "LANKFORD-SCOTT VICTORY FUND"), "C00812412": ("scott", "2022 SENATORS CLASSIC COMMITTEE"),
    "C00823617": ("scott", "NOVEMBER VICTORY FUND"), "C00823609": ("scott", "GREAT OPPORTUNITY PARTY"),
    "C00837518": ("scott", "NRSC VICTORY"), "C00897918": ("scott", "ONE TEAM SENATE MAJORITY"),
}
ALL = list(OWN_ADDED) + list(SHARED)
