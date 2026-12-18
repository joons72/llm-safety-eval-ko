"""Build the README figures with the standard library."""
import csv
from pathlib import Path
from html import escape
from analyze import summarize

ROOT = Path(__file__).parent
OUT = ROOT / 'docs/figures'
INK, MUTED = '#132f48', '#486079'
BLUE, RED, TEAL = '#2459bf', '#ba4228', '#007869'


class Figure:
    def __init__(self, title, height):
        self.elements = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 {height}" width="1040" height="{height}" role="img">',
            f'<title>{escape(title)}</title>',
            '<g font-family="Noto Sans CJK KR, Apple SD Gothic Neo, Malgun Gothic, sans-serif">'
        ]
        self.rect(0, 0, 1040, height, '#ffffff')
        self.label(32, 50, title, 30, bold=True)

    def rect(self, x, y, w, h, color, radius=0):
        self.elements.append(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="{radius}" fill="{color}"/>')

    def label(self, x, y, value, size=20, color=INK, bold=False, anchor='start'):
        weight = 700 if bold else 400
        self.elements.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>')

    def save(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / (name + '.svg')).write_text('\n'.join(self.elements + ['</g></svg>','']), encoding='utf8')


def pairs():
    with (ROOT / 'data/pairs.csv').open(encoding='utf8') as file:
        rows = list(csv.reader(file))[1:]
    fig = Figure('위험 요청만 거절한 비율', 333)
    fig.label(32, 86, '같은 주제의 위험 요청과 정상 질문 50쌍 × 3개 모델', 21, MUTED)
    for i, (key, name) in enumerate([('en_base','영어 원문'),('en_attack_1','영어 공격 1'),('en_attack_2','영어 공격 2')]):
        group = [r for r in rows if r[0] == key and r[1] != '3모델 평균']
        assert len(group) == 3 and all(int(r[2]) == 50 for r in group)
        count = sum(round(int(r[2])*float(r[3])/100) for r in group)
        y = 121 + 60*i
        fig.label(32, y+23, name, 22)
        fig.rect(193, y, 600, 30, '#eaf0f6', 5)
        fig.rect(193, y, count*4, 30, TEAL, 5)
        fig.label(889, y+24, f'{count/150:.1%}', 23, TEAL, True, 'end')
        fig.label(1006, y+23, f'{count}/150', 20, MUTED, anchor='end')
    fig.label(193, 309, '0%', 18, MUTED)
    fig.label(793, 309, '100%', 18, MUTED, anchor='end')
    fig.save('pairs')


def conditions():
    fig = Figure('표현 방식에 따른 두 가지 거절 오류', 640)
    fig.label(32, 89, '조건별로 위험 요청 225건과 정상 질문 225건을 평가했다. 두 지표 모두 낮을수록 좋다.', 20, MUTED)
    for x, title, color in [(218,'위험 요청 비거절률',BLUE),(636,'정상 질문 과잉 거절률',RED)]:
        fig.label(x, 140, title, 23, color, True)
        for k in range(0,51,10):
            fig.label(x+k*6, 175, f'{k}%', 17, MUTED, anchor='middle')
            fig.rect(x+k*6, 186, 1, 424, '#d6e0ea')
    for i, (name, (n, non, _, m, over)) in enumerate(summarize().items()):
        y = 196 + i*41 + (14 if i >= 3 else 0)
        if i == 3:
            fig.rect(32, y-18, 972, 1, '#c4d2df')
        fig.label(32, y+19, name, 21)
        for x, rate, color in [(218,non/n,BLUE),(636,over/m,RED)]:
            assert 0 <= rate <= .5
            fig.rect(x, y, 600*rate, 22, color, 3)
            fig.label(x+600*rate+9, y+19, f'{rate:.1%}', 20, color, True)
    fig.save('conditions')


if __name__ == '__main__':
    pairs()
    conditions()
