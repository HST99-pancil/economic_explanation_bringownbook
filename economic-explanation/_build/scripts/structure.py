"""Book structure from the PDF's own outline (decoded from UTF-16), pdf page of each unit's first page.
Chapter titles are checked against the opener headings in the OCR text by meta.py; the outline has one typo
(卷一第八章 '公用品' for the printed '共用品')."""

VOLUMES = [  # (volume no, pdf start, title as printed on the volume title page)
    (1, 8, "科學說需求"), (2, 256, "收入與成本"), (3, 488, "受價與覓價"),
    (4, 792, "合約的一般理論"), (5, 1022, "國家理論與經濟解釋的理論結構"),
]
VOL_ZH = {1: "卷一", 2: "卷二", 3: "卷三", 4: "卷四", 5: "卷五"}

# (pdf start, kind, number, title). kind: front (front matter), chapter, back (non-chapter text), index.
UNITS = [
    (16, "front", None, "第四版引言"), (18, "front", None, "序：尋尋覓覓五十年"), (28, "front", None, "神州版序"),
    (36, "front", None, "原序"),
    (46, "chapter", 1, "科學的方法"), (78, "chapter", 2, "自私的武斷假設"), (96, "chapter", 3, "缺乏與競爭"),
    (116, "chapter", 4, "功用的理念"), (138, "chapter", 5, "需求定律"), (172, "chapter", 6, "小試牛刀"),
    (194, "chapter", 7, "交易理論與市場需求"), (210, "chapter", 8, "共用品與隔離理論"),
    (226, "chapter", 9, "經濟學的理論結構與哲學性質"), (244, "index", None, "人名索引"),
    (262, "front", None, "第四版引言"),
    (268, "chapter", 1, "市場概論"), (280, "chapter", 2, "利息理論"), (308, "chapter", 3, "宏觀分析的失誤"),
    (346, "chapter", 4, "財富累積的倉庫理論"), (366, "chapter", 5, "成本、租值與盈利"), (396, "chapter", 6, "生產的成本"),
    (424, "chapter", 7, "從出版與專業看成本"), (442, "chapter", 8, "制度的費用"), (476, "index", None, "人名索引"),
    (494, "front", None, "第四版引言"),
    (500, "chapter", 1, "市場的性質"), (526, "chapter", 2, "受價的行為"), (572, "chapter", 3, "壟斷的詛咒與成因"),
    (596, "chapter", 4, "知識資產需要保護嗎？"), (632, "chapter", 5, "反托拉斯的謬誤"),
    (654, "chapter", 6, "成本定論、覓價行為與擠迫理論"), (690, "chapter", 7, "價格分歧與捆綁銷售"),
    (730, "chapter", 8, "訊息費用與市場應對"), (778, "index", None, "人名索引"),
    (798, "front", None, "第四版引言"),
    (804, "chapter", 1, "經濟學的缺環"), (834, "chapter", 2, "科斯定律"), (858, "chapter", 3, "租值消散的變化"),
    (900, "chapter", 4, "收入權利與價格管制"), (918, "chapter", 5, "約束競爭是合約的廣義概念"),
    (944, "chapter", 6, "履行定律與市場現象"), (972, "chapter", 7, "公司的合約性質"), (1010, "index", None, "人名索引"),
    (1028, "front", None, "第四版引言"),
    (1034, "chapter", 1, "從佃農分成到中國制度"), (1094, "chapter", 2, "收入分配與國家理論"),
    (1164, "chapter", 3, "經濟調控與貨幣制度"), (1196, "chapter", 4, "經濟學為何失敗？"),
    (1214, "chapter", 5, "經濟解釋的簡單理論結構"), (1236, "chapter", 6, "一蓑煙雨任平生"),
    (1262, "back", None, "悼文兩則"), (1274, "index", None, "人名索引"),
]
ZH_NUM = "一二三四五六七八九十"


def volume_of(p):
    v = 1
    for n, start, _ in VOLUMES:
        if p >= start:
            v = n
    return v
