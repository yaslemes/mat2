# -*- coding: utf-8 -*-
"""
tronco_piramide.py
===================================================================
Trabalho de Geometria Espacial — UTFPR
Dedução completa do Volume do Tronco de Pirâmide.

Reproduz, passo a passo e com animações suaves, a demonstração feita
em sala (Matemática 4 — Prof. Wellington José Corrêa):

    (1) V_tronco = (1/3)(S_B . h - S_b . d)
    (2) d = k.sqrt(S_b) / (sqrt(S_B) - sqrt(S_b))
    (3) h = k.sqrt(S_B) / (sqrt(S_B) - sqrt(S_b))
    (4) (sqrt(S_B))^3 - (sqrt(S_b))^3 = (sqrt(S_B)-sqrt(S_b))(S_B+sqrt(S_B.S_b)+S_b)

    Resultado final:  V_tronco = (k/3)(S_B + S_b + sqrt(S_B . S_b))

Execução:
    manim -pqh tronco_piramide.py TroncoPiramide

Requisitos: Python 3.12+, Manim Community Edition (>= 0.18).
===================================================================
"""

from manim import (
    Scene, VGroup, Polygon, Line, DashedLine, Dot, MathTex, Text,
    SurroundingRectangle, Brace, FadeIn, FadeOut, Write, Create,
    Transform, ReplacementTransform, TransformMatchingTex, FadeTransform,
    AnimationGroup, LaggedStart, Indicate, Circumscribe, Flash,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    WHITE, GRAY, GRAY_B, BLUE_D, BLUE_B, ORANGE, RED, GREEN, YELLOW,
)
import numpy as np

# ---------------------------------------------------------------------------
# Paleta de cores (consistente em todo o vídeo)
# ---------------------------------------------------------------------------
COR_PIRAMIDE_MAIOR = BLUE_D      # arestas / base da pirâmide VABCD
COR_PIRAMIDE_MENOR = BLUE_B      # base menor A'B'C'D'
COR_TRONCO = ORANGE              # região do tronco (resultado geométrico)
COR_DESTAQUE = RED               # destaques temporários (setas, caixas)
COR_RESULTADO = GREEN            # fórmulas finais / resultados importantes
COR_AUXILIAR = GRAY_B            # linhas auxiliares (alturas, tracejados)

TEMPO_CURTO = 0.8
TEMPO_MEDIO = 1.3
TEMPO_LONGO = 2.0


class TroncoPiramide(Scene):
    """Cena principal: dedução completa do volume do tronco de pirâmide."""

    def construct(self):
        self.diagrama = None          # referência ao desenho da pirâmide
        self.area_texto = LEFT * 3.2  # ponto de ancoragem da coluna de eqs.

        self.abrir_titulo()
        self.construir_diagrama()
        self.mostrar_diferenca_de_volumes()
        self.mostrar_formulas_de_volume()
        self.combinar_em_equacao_1()
        self.mostrar_semelhanca_das_piramides()
        self.deduzir_altura_d()
        self.deduzir_altura_h()
        self.substituir_em_equacao_1()
        self.aplicar_diferenca_de_cubos()
        self.mostrar_formula_final()
        self.encerramento()

    # =====================================================================
    # 0. ABERTURA
    # =====================================================================
    def abrir_titulo(self):
        titulo = Text("Volume do Tronco de Pirâmide", font_size=46)
        subtitulo = Text(
            "Dedução completa — Geometria Espacial (UTFPR)",
            font_size=26, color=GRAY_B,
        ).next_to(titulo, DOWN, buff=0.3)

        grupo = VGroup(titulo, subtitulo)
        self.play(FadeIn(grupo, shift=UP * 0.4), run_time=TEMPO_LONGO)
        self.wait(1.2)
        self.play(FadeOut(grupo), run_time=TEMPO_CURTO)

    # =====================================================================
    # 1. DIAGRAMA GEOMÉTRICO (permanece no lado direito da tela)
    # =====================================================================
    def construir_diagrama(self):
        """Constrói, em 2D esquemático (perspectiva), a pirâmide maior
        VABCD, a pirâmide menor VA'B'C'D' e evidencia as alturas h, d, k."""

        V = np.array([0, 3.0, 0])
        A = np.array([-2.6, -2.5, 0])
        B = np.array([2.6, -2.5, 0])
        C = np.array([1.8, -3.1, 0])
        D = np.array([-3.4, -3.1, 0])
        Ap = np.array([-1.2, -0.2, 0])
        Bp = np.array([1.2, -0.2, 0])
        Cp = np.array([0.8, -0.55, 0])
        Dp = np.array([-1.6, -0.55, 0])

        base_maior = Polygon(A, B, C, D, color=COR_PIRAMIDE_MAIOR, stroke_width=2.5)
        base_menor = Polygon(Ap, Bp, Cp, Dp, color=COR_PIRAMIDE_MENOR, stroke_width=2.5)
        arestas = VGroup(*(Line(V, p, color=WHITE, stroke_width=2) for p in (A, B, C, D)))

        ponto_V = Dot(V, color=WHITE)
        rotulo_V = MathTex("V", font_size=32).next_to(ponto_V, UP, buff=0.15)
        rotulos_base = VGroup(
            MathTex("A", font_size=28).next_to(A, DOWN, buff=0.1),
            MathTex("B", font_size=28).next_to(B, RIGHT, buff=0.1),
            MathTex("C", font_size=28).next_to(C, RIGHT, buff=0.1),
            MathTex("D", font_size=28).next_to(D, LEFT, buff=0.1),
        )
        rotulos_menor = VGroup(
            MathTex("A'", font_size=26).next_to(Ap, LEFT, buff=0.08),
            MathTex("B'", font_size=26).next_to(Bp, RIGHT, buff=0.08),
        )

        # Alturas auxiliares (tracejadas), à esquerda do sólido
        pe_maior = np.array([0, A[1], 0])
        pe_menor = np.array([0, Ap[1], 0])
        linha_h = DashedLine(V + LEFT * 4.2, pe_maior + LEFT * 4.2, color=COR_AUXILIAR)
        linha_d = DashedLine(V + LEFT * 2.8, pe_menor + LEFT * 2.8, color=COR_AUXILIAR)
        linha_k = DashedLine(pe_menor + LEFT * 3.5, pe_maior + LEFT * 3.5, color=COR_AUXILIAR)
        rotulo_h = MathTex("h", color=COR_AUXILIAR).next_to(linha_h, LEFT, buff=0.1)
        rotulo_d = MathTex("d", color=COR_AUXILIAR).next_to(linha_d, LEFT, buff=0.1)
        rotulo_k = MathTex("k", color=COR_AUXILIAR).next_to(linha_k, LEFT, buff=0.1)

        diagrama = VGroup(
            arestas, base_maior, base_menor, ponto_V, rotulo_V,
            rotulos_base, rotulos_menor,
            linha_h, linha_d, linha_k, rotulo_h, rotulo_d, rotulo_k,
        )
        diagrama.scale(0.72).to_edge(RIGHT, buff=0.5)

        self.play(
            LaggedStart(
                Create(arestas),
                Create(base_maior),
                FadeIn(ponto_V), Write(rotulo_V), Write(rotulos_base),
                lag_ratio=0.3,
            ),
            run_time=2.2,
        )
        self.play(Create(base_menor), Write(rotulos_menor), run_time=TEMPO_MEDIO)
        self.play(
            LaggedStart(
                Create(linha_h), Write(rotulo_h),
                Create(linha_d), Write(rotulo_d),
                Create(linha_k), Write(rotulo_k),
                lag_ratio=0.25,
            ),
            run_time=2.0,
        )
        self.wait(0.5)

        self.diagrama = diagrama
        self.base_menor = base_menor
        self.arestas = arestas

    # =====================================================================
    # 2. V_tronco = V_maior - V_menor
    # =====================================================================
    def mostrar_diferenca_de_volumes(self):
        # Realça visualmente o tronco: a região "faltante" entre as duas
        # bases é o próprio sólido de interesse.
        self.play(Circumscribe(self.base_menor, color=COR_TRONCO, run_time=1.4))

        eq = MathTex(
            "V_{\\text{tronco}}", "=", "V_{VABCD}", "-", "V_{VA'B'C'D'}",
        ).scale(0.85)
        eq[0].set_color(COR_TRONCO)
        eq.to_edge(LEFT, buff=0.8).shift(UP * 2.6)

        self.play(Write(eq), run_time=TEMPO_LONGO)
        self.wait(1)
        self.eq_diferenca = eq

    # =====================================================================
    # 3. V = (1/3) S . altura  — para as duas pirâmides
    # =====================================================================
    def mostrar_formulas_de_volume(self):
        formula_maior = MathTex(
            "V_{VABCD}", "=", "\\frac{1}{3}", "\\,S_B", "\\cdot", "h",
        ).scale(0.8)
        formula_menor = MathTex(
            "V_{VA'B'C'D'}", "=", "\\frac{1}{3}", "\\,S_b", "\\cdot", "d",
        ).scale(0.8)

        formulas = VGroup(formula_maior, formula_menor).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        formulas.next_to(self.eq_diferenca, DOWN, buff=0.6, aligned_edge=LEFT)

        self.play(FadeTransform(self.eq_diferenca[2].copy(), formula_maior), run_time=TEMPO_MEDIO)
        self.wait(0.2)
        self.play(FadeTransform(self.eq_diferenca[4].copy(), formula_menor), run_time=TEMPO_MEDIO)
        self.wait(0.8)

        self.formula_maior = formula_maior
        self.formula_menor = formula_menor

    # =====================================================================
    # 4. Equação (1): V_tronco = (1/3)(S_B.h - S_b.d)
    # =====================================================================
    def combinar_em_equacao_1(self):
        eq1 = MathTex(
            "V_{\\text{tronco}}", "=", "\\frac{1}{3}",
            "\\left(", "S_B", "\\cdot", "h", "-", "S_b", "\\cdot", "d", "\\right)",
        ).scale(0.8)
        eq1.next_to(VGroup(self.formula_maior, self.formula_menor), DOWN, buff=0.6, aligned_edge=LEFT)

        self.play(
            ReplacementTransform(self.formula_maior.copy(), eq1),
            ReplacementTransform(self.formula_menor.copy(), eq1),
            run_time=TEMPO_LONGO,
        )
        caixa = SurroundingRectangle(eq1, color=COR_RESULTADO, buff=0.15)
        numero = MathTex("(1)", color=COR_RESULTADO).scale(0.7).next_to(caixa, RIGHT, buff=0.2)
        self.play(Create(caixa), Write(numero), run_time=1.0)
        self.wait(1)

        # Limpa a tela de trabalho, mantendo apenas a Eq. (1) e o diagrama
        self.play(
            FadeOut(self.eq_diferenca), FadeOut(self.formula_maior), FadeOut(self.formula_menor),
            FadeOut(caixa), FadeOut(numero),
            eq1.animate.scale(0.9).to_edge(LEFT, buff=0.8).to_edge(UP, buff=1.0),
            run_time=TEMPO_MEDIO,
        )
        caixa2 = SurroundingRectangle(eq1, color=COR_RESULTADO, buff=0.15)
        numero2 = MathTex("(1)", color=COR_RESULTADO).scale(0.7).next_to(caixa2, RIGHT, buff=0.2)
        self.play(Create(caixa2), Write(numero2), run_time=0.8)

        self.eq1 = eq1
        self.eq1_caixa = VGroup(caixa2, numero2)

    # =====================================================================
    # 5. Semelhança das pirâmides: S_b/S_B = (d/h)^2
    # =====================================================================
    def mostrar_semelhanca_das_piramides(self):
        texto = Text(
            "A pirâmide menor VA'B'C'D' é semelhante à pirâmide maior VABCD:",
            font_size=24,
        ).to_edge(LEFT, buff=0.8).shift(DOWN * 0.3)

        razao_areas = MathTex(
            "\\frac{S_b}{S_B}", "=", "\\left(\\frac{d}{h}\\right)^2",
        ).scale(0.85).next_to(texto, DOWN, buff=0.5, aligned_edge=LEFT)

        razao_raiz = MathTex(
            "\\frac{d}{h}", "=", "\\sqrt{\\frac{S_b}{S_B}}",
            "\\;\\Longrightarrow\\;",
            "d", "=", "\\frac{h\\sqrt{S_b}}{\\sqrt{S_B}}",
        ).scale(0.8).next_to(razao_areas, DOWN, buff=0.5, aligned_edge=LEFT)

        self.play(Write(texto), run_time=TEMPO_MEDIO)
        self.play(Write(razao_areas), run_time=TEMPO_MEDIO)
        self.wait(0.5)
        self.play(TransformMatchingTex(razao_areas.copy(), razao_raiz), run_time=TEMPO_LONGO)
        self.wait(1)

        self.grupo_semelhanca = VGroup(texto, razao_areas, razao_raiz)

    # =====================================================================
    # 6. Dedução de d, usando h = d + k
    # =====================================================================
    def deduzir_altura_d(self):
        self.play(FadeOut(self.grupo_semelhanca), run_time=TEMPO_CURTO)

        passo0 = MathTex("h", "=", "d", "+", "k").scale(0.85)
        passo0.to_edge(LEFT, buff=0.8).shift(UP * 1.2)
        rotulo0 = Text("(pois k é a altura do tronco)", font_size=20, color=GRAY_B)
        rotulo0.next_to(passo0, RIGHT, buff=0.4)

        self.play(Write(passo0), FadeIn(rotulo0, shift=RIGHT * 0.2), run_time=TEMPO_MEDIO)
        self.wait(0.8)

        passo1 = MathTex("d\\sqrt{S_B}", "=", "h\\sqrt{S_b}").scale(0.85)
        passo2 = MathTex("d\\sqrt{S_B}", "=", "(d+k)\\sqrt{S_b}").scale(0.85)
        passo3 = MathTex(
            "d\\left(\\sqrt{S_B}-\\sqrt{S_b}\\right)", "=", "k\\sqrt{S_b}",
        ).scale(0.85)
        resultado_d = MathTex(
            "d", "=", "\\frac{k\\sqrt{S_b}}{\\sqrt{S_B}-\\sqrt{S_b}}",
        ).scale(0.9)

        cadeia = VGroup(passo1, passo2, passo3, resultado_d).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        cadeia.next_to(passo0, DOWN, buff=0.6, aligned_edge=LEFT)

        self.play(FadeOut(rotulo0), Write(passo1), run_time=TEMPO_MEDIO)
        self.wait(0.3)
        self.play(TransformMatchingTex(passo1.copy(), passo2), run_time=TEMPO_MEDIO)
        self.wait(0.3)
        self.play(TransformMatchingTex(passo2.copy(), passo3), run_time=TEMPO_MEDIO)
        self.wait(0.3)
        self.play(TransformMatchingTex(passo3.copy(), resultado_d), run_time=TEMPO_MEDIO)

        caixa_d = SurroundingRectangle(resultado_d, color=COR_RESULTADO, buff=0.12)
        numero_d = MathTex("(2)", color=COR_RESULTADO).scale(0.65).next_to(caixa_d, RIGHT, buff=0.2)
        self.play(Create(caixa_d), Write(numero_d), run_time=0.8)
        self.wait(1)

        self.play(
            FadeOut(passo0), FadeOut(passo1), FadeOut(passo2), FadeOut(passo3),
            run_time=TEMPO_CURTO,
        )
        self.resultado_d = resultado_d
        self.resultado_d_caixa = VGroup(caixa_d, numero_d)
        self.play(
            VGroup(resultado_d, caixa_d, numero_d).animate.to_edge(LEFT, buff=0.8).shift(UP * 1.0),
            run_time=TEMPO_MEDIO,
        )

    # =====================================================================
    # 7. Dedução de h, isolando d = h - k
    # =====================================================================
    def deduzir_altura_h(self):
        passo1 = MathTex("h-k", "=", "d").scale(0.85)
        passo2 = MathTex("h", "=", "d+k").scale(0.85)
        passo3 = MathTex(
            "h", "=", "\\frac{k\\sqrt{S_b}}{\\sqrt{S_B}-\\sqrt{S_b}}", "+", "k",
        ).scale(0.8)
        passo4 = MathTex(
            "h", "=",
            "\\frac{k\\sqrt{S_b}+k\\left(\\sqrt{S_B}-\\sqrt{S_b}\\right)}{\\sqrt{S_B}-\\sqrt{S_b}}",
        ).scale(0.75)
        resultado_h = MathTex(
            "h", "=", "\\frac{k\\sqrt{S_B}}{\\sqrt{S_B}-\\sqrt{S_b}}",
        ).scale(0.9)

        cadeia = VGroup(passo1, passo2, passo3, passo4, resultado_h).arrange(
            DOWN, buff=0.35, aligned_edge=LEFT
        )
        cadeia.next_to(self.resultado_d, DOWN, buff=0.7, aligned_edge=LEFT)

        self.play(Write(passo1), run_time=TEMPO_MEDIO)
        self.wait(0.2)
        self.play(TransformMatchingTex(passo1.copy(), passo2), run_time=TEMPO_MEDIO)
        self.wait(0.2)
        self.play(FadeTransform(VGroup(passo2.copy(), self.resultado_d.copy()), passo3), run_time=TEMPO_LONGO)
        self.wait(0.3)
        self.play(TransformMatchingTex(passo3.copy(), passo4), run_time=TEMPO_MEDIO)
        self.wait(0.3)
        self.play(TransformMatchingTex(passo4.copy(), resultado_h), run_time=TEMPO_MEDIO)

        caixa_h = SurroundingRectangle(resultado_h, color=COR_RESULTADO, buff=0.12)
        numero_h = MathTex("(3)", color=COR_RESULTADO).scale(0.65).next_to(caixa_h, RIGHT, buff=0.2)
        self.play(Create(caixa_h), Write(numero_h), run_time=0.8)
        self.wait(1)

        self.play(
            FadeOut(passo1), FadeOut(passo2), FadeOut(passo3), FadeOut(passo4),
            run_time=TEMPO_CURTO,
        )
        self.resultado_h = resultado_h
        self.resultado_h_caixa = VGroup(caixa_h, numero_h)

        # Guarda tudo o que precisa permanecer visível (Eq. 1, 2 e 3)
        self.play(
            FadeOut(self.diagrama),  # o diagrama já cumpriu seu papel didático
            VGroup(self.resultado_d, self.resultado_d_caixa).animate.to_edge(UP, buff=1.6).to_edge(LEFT, buff=0.8),
            VGroup(resultado_h, caixa_h, numero_h).animate.to_edge(UP, buff=2.6).to_edge(LEFT, buff=0.8),
            self.eq1.animate.to_edge(UP, buff=0.6).to_edge(LEFT, buff=0.8),
            self.eq1_caixa.animate.to_edge(UP, buff=0.6).to_edge(LEFT, buff=0.8),
            run_time=TEMPO_LONGO,
        )

    # =====================================================================
    # 8. Substituição de (2) e (3) em (1) — desenvolvimento das contas
    # =====================================================================
    def substituir_em_equacao_1(self):
        titulo = Text(
            "Substituindo (2) e (3) em (1):", font_size=26,
        ).to_edge(LEFT, buff=0.8).shift(DOWN * 0.3)
        self.play(Write(titulo), run_time=TEMPO_MEDIO)

        passo1 = MathTex(
            "V_{\\text{tronco}}", "=",
            "\\frac{1}{3}", "\\Big[", "S_B", "\\cdot",
            "\\Big(", "\\frac{k\\sqrt{S_B}}{\\sqrt{S_B}-\\sqrt{S_b}}", "\\Big)",
            "-", "S_b", "\\cdot",
            "\\Big(", "\\frac{k\\sqrt{S_b}}{\\sqrt{S_B}-\\sqrt{S_b}}", "\\Big)",
            "\\Big]",
        ).scale(0.62)

        passo2 = MathTex(
            "V_{\\text{tronco}}", "=", "\\frac{k}{3}",
            "\\left[", "\\frac{\\left(\\sqrt{S_B}\\right)^3-\\left(\\sqrt{S_b}\\right)^3}{\\sqrt{S_B}-\\sqrt{S_b}}", "\\right]",
        ).scale(0.75)

        cadeia = VGroup(passo1, passo2).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        cadeia.next_to(titulo, DOWN, buff=0.5, aligned_edge=LEFT)

        self.play(Write(passo1), run_time=2.4)
        self.wait(1)
        self.play(
            Indicate(passo1, color=COR_DESTAQUE, scale_factor=1.03),
            run_time=1.0,
        )
        self.play(TransformMatchingTex(passo1.copy(), passo2), run_time=TEMPO_LONGO)

        caixa4 = SurroundingRectangle(passo2, color=COR_RESULTADO, buff=0.12)
        numero4 = MathTex("(4)", color=COR_RESULTADO).scale(0.6).next_to(caixa4, RIGHT, buff=0.2)
        self.play(Create(caixa4), Write(numero4), run_time=0.8)
        self.wait(1)

        self.play(FadeOut(titulo), FadeOut(passo1), run_time=TEMPO_CURTO)
        self.play(
            VGroup(passo2, caixa4, numero4).animate.to_edge(LEFT, buff=0.8).shift(UP * 0.3),
            run_time=TEMPO_MEDIO,
        )
        self.equacao_pre_diferenca = passo2

    # =====================================================================
    # 9. Identidade x^3 - y^3 = (x-y)(x^2+xy+y^2) aplicada ao numerador
    # =====================================================================
    def aplicar_diferenca_de_cubos(self):
        titulo = Text("Diferença de dois cubos:", font_size=26, color=COR_DESTAQUE)
        titulo.next_to(self.equacao_pre_diferenca, DOWN, buff=0.7, aligned_edge=LEFT)

        identidade = MathTex(
            "x^3-y^3", "=", "(x-y)\\left(x^2+xy+y^2\\right)",
        ).scale(0.85)
        identidade.next_to(titulo, DOWN, buff=0.4, aligned_edge=LEFT)
        caixa_id = SurroundingRectangle(identidade, color=COR_DESTAQUE, buff=0.15)

        self.play(Write(titulo), run_time=TEMPO_MEDIO)
        self.play(Write(identidade), run_time=TEMPO_MEDIO)
        self.play(Create(caixa_id), run_time=0.6)
        self.wait(1)

        substituicao = MathTex(
            "x=\\sqrt{S_B}", ",\\quad", "y=\\sqrt{S_b}",
        ).scale(0.8).next_to(identidade, DOWN, buff=0.5, aligned_edge=LEFT)
        self.play(Write(substituicao), run_time=TEMPO_MEDIO)
        self.wait(0.5)

        aplicada = MathTex(
            "\\left(\\sqrt{S_B}\\right)^3-\\left(\\sqrt{S_b}\\right)^3", "=",
            "\\left(\\sqrt{S_B}-\\sqrt{S_b}\\right)\\left(S_B+\\sqrt{S_B\\,S_b}+S_b\\right)",
        ).scale(0.6)
        aplicada.next_to(substituicao, DOWN, buff=0.5, aligned_edge=LEFT)

        self.play(
            FadeTransform(VGroup(identidade.copy(), substituicao.copy()), aplicada),
            run_time=TEMPO_LONGO,
        )
        self.wait(1)

        self.play(
            FadeOut(titulo), FadeOut(identidade), FadeOut(caixa_id), FadeOut(substituicao),
            run_time=TEMPO_CURTO,
        )
        self.play(aplicada.animate.next_to(self.equacao_pre_diferenca, DOWN, buff=0.6, aligned_edge=LEFT))
        self.identidade_aplicada = aplicada

    # =====================================================================
    # 10. Cancelamento e fórmula final
    # =====================================================================
    def mostrar_formula_final(self):
        cancelado = MathTex(
            "V_{\\text{tronco}}", "=", "\\frac{k}{3}",
            "\\left[", "\\frac{\\left(\\sqrt{S_B}-\\sqrt{S_b}\\right)\\left(S_B+\\sqrt{S_B S_b}+S_b\\right)}{\\sqrt{S_B}-\\sqrt{S_b}}", "\\right]",
        ).scale(0.58)
        cancelado.next_to(self.identidade_aplicada, DOWN, buff=0.6, aligned_edge=LEFT)

        self.play(
            ReplacementTransform(
                VGroup(self.equacao_pre_diferenca.copy(), self.identidade_aplicada.copy()),
                cancelado,
            ),
            run_time=TEMPO_LONGO,
        )
        self.wait(0.8)

        # Anima o "corte" visual do fator comum (sqrt(S_B) - sqrt(S_b))
        self.play(Indicate(cancelado, color=COR_DESTAQUE, scale_factor=1.02), run_time=1.0)

        formula_final = MathTex(
            "V_{\\text{tronco}}", "=", "\\frac{k}{3}\\left(S_B+S_b+\\sqrt{S_B\\,S_b}\\right)",
        ).scale(0.85)
        formula_final.next_to(cancelado, DOWN, buff=0.7, aligned_edge=LEFT)

        self.play(TransformMatchingTex(cancelado.copy(), formula_final), run_time=TEMPO_LONGO)
        self.wait(0.6)

        # Renomeia k -> h (altura do tronco), notação final padrão
        formula_final_h = MathTex(
            "V_{\\text{tronco}}", "=", "\\frac{h}{3}\\left(S_B+S_b+\\sqrt{S_B\\,S_b}\\right)",
        ).scale(1.0)

        self.play(
            FadeOut(self.equacao_pre_diferenca), FadeOut(self.identidade_aplicada), FadeOut(cancelado),
            run_time=TEMPO_CURTO,
        )
        formula_final_h.move_to(ORIGIN)
        self.play(TransformMatchingTex(formula_final, formula_final_h), run_time=TEMPO_LONGO)

        caixa_final = SurroundingRectangle(formula_final_h, color=COR_RESULTADO, buff=0.3)
        self.play(Create(caixa_final), Flash(formula_final_h, color=COR_RESULTADO, line_length=0.4))
        self.wait(1.5)

        legenda = Text(
            "(h = altura do tronco; S_B e S_b = áreas das bases maior e menor)",
            font_size=20, color=GRAY_B,
        ).next_to(formula_final_h, DOWN, buff=0.5)
        self.play(FadeIn(legenda, shift=UP * 0.2), run_time=TEMPO_MEDIO)
        self.wait(2)

        self.formula_final_grupo = VGroup(formula_final_h, caixa_final, legenda)

    # =====================================================================
    # 11. ENCERRAMENTO
    # =====================================================================
    def encerramento(self):
        self.play(FadeOut(self.formula_final_grupo), run_time=TEMPO_MEDIO)
        fim = Text("Fim da Parte 1", font_size=40, color=COR_RESULTADO)
        self.play(FadeIn(fim, shift=UP * 0.3), run_time=TEMPO_MEDIO)
        self.wait(1.5)
        self.play(FadeOut(fim), run_time=TEMPO_CURTO)