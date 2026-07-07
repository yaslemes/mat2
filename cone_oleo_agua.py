# -*- coding: utf-8 -*-
"""
cone_oleo_agua.py
===================================================================
Trabalho de Geometria Espacial — UTFPR
Resolução completa do exercício (EsPCEx-SP):

    Um recipiente cônico (vértice para baixo), raio da base R e
    altura h, está completamente cheio de água e óleo. A superfície
    de separação entre os líquidos está inicialmente na metade da
    altura do cone. Abre-se uma torneira no vértice; ela escoa até
    que toda a água (e nenhuma gota de óleo) tenha saído. Pede-se a
    altura x do nível de óleo, medida a partir do vértice.

Ideia central (semelhança de triângulos + volumes de cone):
    r(z) = (R/h) z            -> raio da seção a uma altura z do vértice
    V(z) = (1/3) pi r(z)^2 z = C z^3 ,   C = pi R^2 / (3 h^2)

    V_agua  = V(h/2) = C (h/2)^3 = C h^3 / 8
    V_oleo  = V(h) - V_agua = (7/8) C h^3

    Ao final do escoamento, TODO o óleo ocupa o cone do vértice até x:
        C x^3 = (7/8) C h^3  =>  x^3 = 7h^3/8  =>  x = (h/2) . cbrt(7)

Execução:
    manim -pqh cone_oleo_agua.py ConeOleoAgua

Requisitos: Python 3.12+, Manim Community Edition (>= 0.18).
===================================================================
"""

from manim import (
    MovingCameraScene, VGroup, VMobject, Polygon, Line, DashedLine,
    Dot, MathTex, Text, Brace, SurroundingRectangle,
    FadeIn, FadeOut, Write, Create, Uncreate, Transform,
    ReplacementTransform, TransformMatchingTex, FadeTransform,
    AnimationGroup, LaggedStart, Succession, Indicate, Flash, FocusOn,
    ValueTracker, always_redraw, Rotate,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    WHITE, GRAY, GRAY_B, BLUE, BLUE_D, YELLOW, YELLOW_D, GREEN, RED,
)
import numpy as np

# ---------------------------------------------------------------------------
# Paleta de cores (consistente em todo o vídeo)
# ---------------------------------------------------------------------------
COR_AGUA = BLUE
COR_OLEO = YELLOW
COR_RESULTADO = GREEN
COR_DESTAQUE = RED
COR_AUXILIAR = GRAY_B

# ---------------------------------------------------------------------------
# Geometria do desenho (unidades de cena; representam h = 1 e R = 1
# de forma NORMALIZADA — a matemática desenvolvida na tela permanece
# simbólica, em função de R e h, mas o desenho usa a versão numérica
# para que a animação de escoamento seja fluida e exata).
# ---------------------------------------------------------------------------
APICE = DOWN * 2.4          # vértice do cone (ponto V / torneira)
ALTURA_DESENHO = 4.6        # comprimento (em cena) que representa h
RAIO_DESENHO = 2.1          # comprimento (em cena) que representa R


def ponto_cone(z_frac: float, lado: int) -> np.ndarray:
    """Converte uma altura normalizada z_frac (0 a 1, medida a partir do
    vértice) e um lado (-1 esquerda, +1 direita) num ponto da cena, usando
    a relação de semelhança r(z) = R.(z/h)."""
    x = lado * RAIO_DESENHO * z_frac
    y = APICE[1] + ALTURA_DESENHO * z_frac
    return np.array([x, y, 0.0])


class ConeOleoAgua(MovingCameraScene):
    """Cena principal: cone com água e óleo, torneira e dedução de x."""

    def construct(self):
        self.introducao()
        self.construir_cone_vazio()
        self.preencher_com_liquidos()
        self.identificar_elementos_geometricos()
        self.mostrar_semelhanca_de_triangulos()
        self.calcular_volumes_iniciais()
        self.abrir_torneira_e_escoar()
        self.resolver_para_x()
        self.conclusao()

    # =====================================================================
    # 0. INTRODUÇÃO
    # =====================================================================
    def introducao(self):
        titulo = Text("Cone com Água e Óleo", font_size=44)
        subtitulo = Text(
            "Um problema clássico de vestibular (EsPCEx-SP)",
            font_size=24, color=GRAY_B,
        ).next_to(titulo, DOWN, buff=0.3)
        grupo = VGroup(titulo, subtitulo)

        self.play(FadeIn(grupo, shift=UP * 0.3), run_time=1.6)
        self.wait(1.2)
        self.play(FadeOut(grupo), run_time=0.7)

    # =====================================================================
    # 1. CONSTRUÇÃO DO CONE (contorno vazio)
    # =====================================================================
    def construir_cone_vazio(self):
        topo_esq = ponto_cone(1.0, -1)
        topo_dir = ponto_cone(1.0, +1)

        lado_esq = Line(APICE, topo_esq, color=WHITE, stroke_width=3)
        lado_dir = Line(APICE, topo_dir, color=WHITE, stroke_width=3)
        base_topo = DashedLine(topo_esq, topo_dir, color=WHITE, stroke_width=2)

        contorno = VGroup(lado_esq, lado_dir, base_topo)
        contorno.to_edge(LEFT, buff=1.3)

        self.play(LaggedStart(Create(lado_esq), Create(lado_dir), Create(base_topo), lag_ratio=0.35), run_time=2.0)
        self.wait(0.4)

        self.contorno = contorno
        self.deslocamento = contorno.get_center() - VGroup(
            Line(APICE, topo_esq), Line(APICE, topo_dir)
        ).get_center()

        # Recalcula os pontos-chave já deslocados para o layout final
        self._offset = contorno.get_x() - 0  # deslocamento horizontal aplicado

    def _p(self, z_frac: float, lado: int) -> np.ndarray:
        """Ponto do cone já considerando o deslocamento de `to_edge(LEFT)`."""
        base = ponto_cone(z_frac, lado)
        return base + RIGHT * self._offset

    # =====================================================================
    # 2. PREENCHIMENTO COM ÁGUA E ÓLEO (estado inicial: interface em h/2)
    # =====================================================================
    def preencher_com_liquidos(self):
        apice_desl = APICE + RIGHT * self._offset

        agua = Polygon(
            apice_desl, self._p(0.5, +1), self._p(0.5, -1),
            color=COR_AGUA, fill_color=COR_AGUA, fill_opacity=0.75, stroke_width=1,
        )
        oleo = Polygon(
            self._p(0.5, -1), self._p(0.5, +1), self._p(1.0, +1), self._p(1.0, -1),
            color=COR_OLEO, fill_color=COR_OLEO, fill_opacity=0.75, stroke_width=1,
        )

        rotulo_agua = Text("água", font_size=22, color=WHITE).move_to(
            apice_desl + UP * 0.7
        )
        rotulo_oleo = Text("óleo", font_size=22, color=WHITE).move_to(
            apice_desl + UP * (ALTURA_DESENHO * 0.75)
        )

        self.play(FadeIn(agua), run_time=1.0)
        self.play(Write(rotulo_agua), run_time=0.6)
        self.wait(0.3)
        self.play(FadeIn(oleo), run_time=1.0)
        self.play(Write(rotulo_oleo), run_time=0.6)
        self.wait(0.6)

        # Linha tracejada destacando a superfície de separação (interface)
        interface = DashedLine(self._p(0.5, -1), self._p(0.5, +1), color=COR_DESTAQUE, stroke_width=3)
        self.play(Create(interface), Flash(interface.get_center(), color=COR_DESTAQUE), run_time=1.0)
        self.wait(0.5)

        self.agua, self.oleo = agua, oleo
        self.rotulo_agua, self.rotulo_oleo = rotulo_agua, rotulo_oleo
        self.interface = interface

    # =====================================================================
    # 3. ELEMENTOS GEOMÉTRICOS: R, h, h/2
    # =====================================================================
    def identificar_elementos_geometricos(self):
        apice_desl = APICE + RIGHT * self._offset

        # Altura total h
        linha_h = DashedLine(
            apice_desl + LEFT * 1.2, self._p(1.0, -1) + LEFT * 1.2 + UP * 0,
            color=COR_AUXILIAR,
        )
        # Corrige extremidade superior para ficar exatamente à altura do topo
        linha_h = DashedLine(
            apice_desl + LEFT * 1.2,
            np.array([apice_desl[0] - 1.2, self._p(1.0, 0)[1], 0]),
            color=COR_AUXILIAR,
        )
        rotulo_h = MathTex("h", color=COR_AUXILIAR).next_to(linha_h, LEFT, buff=0.15)

        # Altura h/2 (posição da interface)
        rotulo_meio = MathTex(
            "\\frac{h}{2}", color=COR_DESTAQUE,
        ).next_to(self.interface, RIGHT, buff=0.2)

        # Raio R no topo
        seta_R = Line(
            self._p(1.0, 0), self._p(1.0, +1), color=COR_AUXILIAR,
        )
        seta_R.shift(UP * 0.25)
        rotulo_R = MathTex("R", color=COR_AUXILIAR).next_to(seta_R, UP, buff=0.1)

        self.play(
            LaggedStart(
                Create(linha_h), Write(rotulo_h),
                Write(rotulo_meio),
                Create(seta_R), Write(rotulo_R),
                lag_ratio=0.3,
            ),
            run_time=2.2,
        )
        self.wait(0.8)

        self.rotulo_h = rotulo_h
        self.rotulo_R = rotulo_R
        self.linha_h = linha_h
        self.seta_R = seta_R
        self.rotulo_meio = rotulo_meio

    # =====================================================================
    # 4. SEMELHANÇA DE TRIÂNGULOS -> r(z) = (R/h) z
    # =====================================================================
    def mostrar_semelhanca_de_triangulos(self):
        # Foca a câmera no cone para evidenciar os triângulos semelhantes
        self.play(self.camera.frame.animate.scale(0.85).move_to(self.contorno.get_center()), run_time=1.2)

        apice_desl = APICE + RIGHT * self._offset
        triangulo_total = Polygon(
            apice_desl, self._p(1.0, -1), self._p(1.0, +1),
            color=COR_DESTAQUE, stroke_width=3, fill_opacity=0,
        )
        triangulo_parcial = Polygon(
            apice_desl, self._p(0.5, -1), self._p(0.5, +1),
            color=COR_RESULTADO, stroke_width=3, fill_opacity=0,
        )

        self.play(Create(triangulo_total), run_time=1.0)
        self.wait(0.3)
        self.play(Create(triangulo_parcial), run_time=1.0)
        self.wait(0.5)

        texto = Text(
            "Os triângulos são semelhantes (mesmo ângulo no vértice):",
            font_size=20,
        ).to_corner(UP + RIGHT, buff=0.4).shift(DOWN * 0.3)

        formula = MathTex(
            "\\frac{r(z)}{z}", "=", "\\frac{R}{h}",
            "\\;\\Longrightarrow\\;", "r(z)", "=", "\\frac{R}{h}\\,z",
        ).scale(0.75).next_to(texto, DOWN, buff=0.35)

        self.play(Write(texto), run_time=1.0)
        self.play(Write(formula), run_time=1.4)
        self.wait(1.2)

        self.play(
            Uncreate(triangulo_total), Uncreate(triangulo_parcial),
            self.camera.frame.animate.scale(1 / 0.85).move_to(ORIGIN),
            run_time=1.2,
        )
        self.formula_raio = formula
        self.texto_semelhanca = texto

    # =====================================================================
    # 5. VOLUMES: água, óleo e volume total (fórmula do cone em função de z)
    # =====================================================================
    def calcular_volumes_iniciais(self):
        self.play(FadeOut(self.texto_semelhanca), run_time=0.5)
        self.play(self.formula_raio.animate.to_corner(UP + RIGHT, buff=0.4))

        formula_volume = MathTex(
            "V(z)", "=", "\\frac{1}{3}\\pi\\,r(z)^2\\,z",
            "=", "\\frac{\\pi R^2}{3h^2}\\,z^3",
        ).scale(0.7).next_to(self.formula_raio, DOWN, buff=0.4, aligned_edge=RIGHT)
        self.play(Write(formula_volume), run_time=1.6)
        self.wait(0.8)

        constante = MathTex(
            "C", "=", "\\frac{\\pi R^2}{3h^2}", "\\quad\\Rightarrow\\quad", "V(z)=C\\,z^3",
        ).scale(0.7).next_to(formula_volume, DOWN, buff=0.35, aligned_edge=RIGHT)
        self.play(TransformMatchingTex(formula_volume.copy(), constante), run_time=1.2)
        self.wait(0.8)

        v_agua = MathTex(
            "V_{\\text{água}}", "=", "V\\!\\left(\\frac{h}{2}\\right)",
            "=", "C\\left(\\frac{h}{2}\\right)^3", "=", "\\frac{C\\,h^3}{8}",
        ).scale(0.65).next_to(constante, DOWN, buff=0.4, aligned_edge=RIGHT)
        v_agua[0].set_color(COR_AGUA)

        v_total = MathTex(
            "V_{\\text{total}}", "=", "V(h)", "=", "C\\,h^3",
        ).scale(0.65).next_to(v_agua, DOWN, buff=0.35, aligned_edge=RIGHT)

        v_oleo = MathTex(
            "V_{\\text{óleo}}", "=", "V_{\\text{total}}-V_{\\text{água}}",
            "=", "C h^3-\\frac{C h^3}{8}", "=", "\\frac{7}{8}\\,C\\,h^3",
        ).scale(0.62).next_to(v_total, DOWN, buff=0.4, aligned_edge=RIGHT)
        v_oleo[0].set_color(COR_OLEO)

        self.play(Write(v_agua), run_time=1.4)
        self.wait(0.5)
        self.play(Write(v_total), run_time=1.0)
        self.wait(0.5)
        self.play(FadeTransform(VGroup(v_agua.copy(), v_total.copy()), v_oleo), run_time=1.6)
        self.wait(1.0)

        caixa_oleo = SurroundingRectangle(v_oleo, color=COR_RESULTADO, buff=0.1)
        self.play(Create(caixa_oleo), run_time=0.6)
        self.wait(1)

        self.v_agua, self.v_total, self.v_oleo = v_agua, v_total, v_oleo
        self.caixa_oleo = caixa_oleo
        self.painel_formulas = VGroup(
            self.formula_raio, formula_volume, constante, v_agua, v_total, v_oleo, caixa_oleo,
        )

    # =====================================================================
    # 6. ABERTURA DA TORNEIRA E ESCOAMENTO DA ÁGUA
    # =====================================================================
    def abrir_torneira_e_escoar(self):
        apice_desl = APICE + RIGHT * self._offset

        # Desenha a torneira: um pequeno "bico" saindo do vértice, com uma
        # alavanca (linha) que gira para indicar a abertura.
        corpo_torneira = Line(
            apice_desl, apice_desl + DOWN * 0.4, color=COR_AUXILIAR, stroke_width=6,
        )
        alavanca = Line(
            apice_desl + DOWN * 0.4, apice_desl + DOWN * 0.4 + RIGHT * 0.35,
            color=COR_DESTAQUE, stroke_width=5,
        )
        torneira = VGroup(corpo_torneira, alavanca)

        self.play(FocusOn(apice_desl, color=COR_DESTAQUE), run_time=0.8)
        self.play(Create(torneira), run_time=0.8)
        self.wait(0.3)

        rotulo_abrir = Text("Abrindo a torneira...", font_size=22, color=COR_DESTAQUE)
        rotulo_abrir.next_to(torneira, DOWN, buff=0.3)
        self.play(
            Write(rotulo_abrir),
            Rotate(alavanca, angle=-PI / 3, about_point=alavanca.get_start(), run_time=0.6),
        )
        self.wait(0.3)
        self.play(FadeOut(rotulo_abrir), run_time=0.4)

        # ValueTracker que controla a fração de água já escoada (0 -> 1)
        escoamento = ValueTracker(0.0)

        def z_agua() -> float:
            """Altura normalizada da superfície da água durante o escoamento."""
            s = escoamento.get_value()
            return ((1.0 - s) ** (1 / 3)) / 2.0

        def z_total() -> float:
            """Altura normalizada do topo do líquido (água + óleo restantes)."""
            s = escoamento.get_value()
            return ((8.0 - s) ** (1 / 3)) / 2.0

        def redesenhar_agua() -> Polygon:
            zw = z_agua()
            if zw < 1e-4:
                # Água esgotada: polígono degenerado (praticamente invisível)
                return Polygon(
                    apice_desl, apice_desl, apice_desl,
                    color=COR_AGUA, fill_color=COR_AGUA, fill_opacity=0.0, stroke_width=0,
                )
            return Polygon(
                apice_desl, self._p(zw, +1), self._p(zw, -1),
                color=COR_AGUA, fill_color=COR_AGUA, fill_opacity=0.75, stroke_width=1,
            )

        def redesenhar_oleo() -> Polygon:
            zw = z_agua()
            zt = z_total()
            return Polygon(
                self._p(zw, -1), self._p(zw, +1), self._p(zt, +1), self._p(zt, -1),
                color=COR_OLEO, fill_color=COR_OLEO, fill_opacity=0.75, stroke_width=1,
            )

        agua_animada = always_redraw(redesenhar_agua)
        oleo_animado = always_redraw(redesenhar_oleo)

        self.remove(self.agua, self.oleo)
        self.add(agua_animada, oleo_animado)
        self.play(
            FadeOut(self.rotulo_agua), FadeOut(self.rotulo_oleo),
            FadeOut(self.interface), FadeOut(self.rotulo_meio),
            run_time=0.5,
        )

        rotulo_escoando = Text("A água escoa; o óleo desce...", font_size=22, color=COR_AUXILIAR)
        rotulo_escoando.to_edge(DOWN, buff=0.5)
        self.play(Write(rotulo_escoando), run_time=0.7)

        self.play(escoamento.animate.set_value(1.0), run_time=4.5, rate_func=lambda t: t)
        self.wait(0.5)
        self.play(FadeOut(rotulo_escoando), run_time=0.5)

        # Marca a posição final do óleo (altura x)
        zt_final = z_total()
        linha_x = DashedLine(self._p(zt_final, -1), self._p(zt_final, +1), color=COR_RESULTADO, stroke_width=3)
        rotulo_x = MathTex("x", color=COR_RESULTADO).next_to(linha_x, RIGHT, buff=0.2)
        self.play(Create(linha_x), Write(rotulo_x), run_time=1.0)
        self.wait(1)

        self.torneira = torneira
        self.agua_animada, self.oleo_animado = agua_animada, oleo_animado
        self.linha_x, self.rotulo_x = linha_x, rotulo_x

    # =====================================================================
    # 7. RESOLUÇÃO ALGÉBRICA: encontrar x
    # =====================================================================
    def resolver_para_x(self):
        titulo = Text(
            "Ao final: todo o óleo ocupa o cone do vértice até x.",
            font_size=22,
        ).to_corner(UP + RIGHT, buff=0.4).shift(DOWN * 2.6)
        self.play(FadeOut(self.painel_formulas[:-1]), FadeOut(self.caixa_oleo), run_time=0.6)
        self.play(Write(titulo), run_time=1.2)

        eq1 = MathTex("C\\,x^3", "=", "V_{\\text{óleo}}", "=", "\\frac{7}{8}\\,C\\,h^3").scale(0.75)
        eq1.next_to(titulo, DOWN, buff=0.4)

        eq2 = MathTex("x^3", "=", "\\frac{7}{8}\\,h^3").scale(0.8)
        eq2.next_to(eq1, DOWN, buff=0.35)

        eq3 = MathTex("x", "=", "h\\sqrt[3]{\\frac{7}{8}}", "=", "\\frac{h}{2}\\sqrt[3]{7}").scale(0.85)
        eq3.next_to(eq2, DOWN, buff=0.4)

        self.play(Write(eq1), run_time=1.4)
        self.wait(0.5)
        self.play(TransformMatchingTex(eq1.copy(), eq2), run_time=1.2)
        self.wait(0.5)
        self.play(TransformMatchingTex(eq2.copy(), eq3), run_time=1.4)

        caixa = SurroundingRectangle(eq3, color=COR_RESULTADO, buff=0.15)
        self.play(Create(caixa), Flash(eq3.get_center(), color=COR_RESULTADO), run_time=1.0)
        self.wait(1.5)

        self.titulo_resolucao = titulo
        self.eq1, self.eq2, self.eq3, self.caixa_final = eq1, eq2, eq3, caixa

    # =====================================================================
    # 8. CONCLUSÃO
    # =====================================================================
    def conclusao(self):
        self.play(
            FadeOut(self.titulo_resolucao), FadeOut(self.eq1), FadeOut(self.eq2),
            run_time=0.6,
        )
        self.play(
            VGroup(self.eq3, self.caixa_final).animate.move_to(ORIGIN + UP * 2.6),
            run_time=1.0,
        )

        resposta = Text(
            "A altura do óleo, medida a partir do vértice, é x = (h/2)·∛7",
            font_size=24, color=COR_RESULTADO,
        ).next_to(self.eq3, DOWN, buff=0.6)
        self.play(FadeIn(resposta, shift=UP * 0.2), run_time=1.0)
        self.wait(2.5)

        self.play(
            FadeOut(self.eq3), FadeOut(self.caixa_final), FadeOut(resposta),
            FadeOut(self.contorno), FadeOut(self.agua_animada), FadeOut(self.oleo_animado),
            FadeOut(self.torneira), FadeOut(self.linha_x), FadeOut(self.rotulo_x),
            FadeOut(self.rotulo_h), FadeOut(self.rotulo_R), FadeOut(self.linha_h), FadeOut(self.seta_R),
            run_time=1.2,
        )

        fim = Text("Fim da Parte 2", font_size=40, color=COR_RESULTADO)
        self.play(FadeIn(fim, shift=UP * 0.3), run_time=1.0)
        self.wait(1.5)
        self.play(FadeOut(fim), run_time=0.7)