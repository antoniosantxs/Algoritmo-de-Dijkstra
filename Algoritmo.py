"""
==============================================================================
 VISUALIZADOR DIDÁTICO DO ALGORITMO DE DIJKSTRA - VERSÃO APRESENTAÇÃO
==============================================================================
Autor: Engenheiro de Software (Python / UI-UX / Algoritmos de Grafos)

CONTEXTO:
    Esta versão foi pensada especificamente para uma APRESENTAÇÃO ACADÊMICA.
    O objetivo principal não é apenas calcular o caminho mais curto, mas
    EXPLICAR VISUALMENTE, passo a passo, como o Algoritmo de Dijkstra
    "pensa" durante sua execução.

LAYOUT DA TELA:

    +--------------------------------------------------+-----------------------+
    |  BARRA SUPERIOR: modos de edição + controles de simulação + velocidade  |
    +--------------------------------------------------+-----------------------+
    |                                                    |   TABELA DIJKSTRA     |
    |         CANVAS DO GRAFO (nós A, B, C...)          |   Node | Dist | Prev  |
    |                                                    |                       |
    +--------------------------------------------------+-----------------------+
    |  RODAPÉ: Nós Visitados / Não Visitados  +  LOG DE EXECUÇÃO (rolagem)     |
    +----------------------------------------------------------------------------+

CONTROLE DE FLUXO (pensado para apresentação ao vivo):
    - "▶ Iniciar Simulação"  -> valida o grafo e cria o gerador do algoritmo.
    - "⏭ Próximo Passo"      -> avança MANUALMENTE um único evento do algoritmo
                                 (ideal para explicar cada detalhe à plateia).
    - "⏯ Auto-Play"          -> reproduz os passos automaticamente, respeitando
                                 o delay definido no slider de velocidade.
    - "🔄 Reset Simulação"   -> reinicia o estado do algoritmo (mantém o grafo
                                 criado, permitindo repetir a demonstração).
    - "🧹 Limpar Grafo"      -> apaga tudo para montar um novo cenário do zero.

    O algoritmo é implementado como um GERADOR (generator) que produz eventos
    MUITO GRANULARES (início de análise de um nó, verificação de cada aresta,
    relaxamento bem-sucedido ou não, fechamento do nó). Isso permite que cada
    clique em "Próximo Passo" corresponda a UMA FRASE DE EXPLICAÇÃO no painel
    de Log, tornando a apresentação extremamente didática.

Execução:  python dijkstra_gui_apresentacao.py
==============================================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import heapq
import string

# ------------------------------------------------------------------------
# PALETA DE CORES (Dark Mode - estilo "simulador profissional")
# ------------------------------------------------------------------------
COR_FUNDO = "#0B1220"
COR_PAINEL = "#141C2E"
COR_PAINEL_CLARO = "#1E293B"
COR_BORDA = "#334155"

COR_NO_PADRAO = "#64748B"        # cinza-azulado - nó ainda não processado
COR_NO_ORIGEM = "#0EA5E9"        # azul vibrante - nó de origem
COR_NO_DESTINO = "#EF4444"       # vermelho - nó de destino
COR_NO_ATUAL = "#F97316"         # laranja - nó sendo analisado agora (pisca)
COR_NO_VIZINHO_AVALIADO = "#FACC15"  # amarelo - vizinho sendo avaliado
COR_NO_VISITADO = "#8B5CF6"      # roxo - nó definitivamente fechado
COR_NO_CAMINHO = "#22C55E"       # verde brilhante - caminho final (sucesso)

COR_ARESTA_PADRAO = "#475569"
COR_ARESTA_AVALIANDO = "#FACC15"
COR_ARESTA_CAMINHO = "#22C55E"

COR_TABELA_FLASH = "#334155"

FONTE_PADRAO = ("Segoe UI", 10)
FONTE_TITULO = ("Segoe UI", 14, "bold")
FONTE_NO = ("Segoe UI", 12, "bold")
RAIO_NO = 24

DELAY_PADRAO_MS = 1500  # delay padrão do Auto-Play (1.5s), conforme solicitado


def gerar_rotulo(indice):
    """Gera rótulos estilo 'colunas do Excel': A, B, C, ..., Z, AA, AB..."""
    rotulo = ""
    indice += 1
    while indice > 0:
        indice, resto = divmod(indice - 1, 26)
        rotulo = string.ascii_uppercase[resto] + rotulo
    return rotulo


# ==========================================================================
# CLASSE Graph
# Estrutura de dados do grafo + Dijkstra implementado como GERADOR GRANULAR.
# Cada "yield" representa um micro-evento didático do algoritmo.
# ==========================================================================
class Graph:
    def __init__(self):
        self.nodes = {}       # {rotulo: (x, y)}
        self.adjacency = {}   # {rotulo: [(vizinho, peso), ...]}
        self._contador = 0

    def add_node(self, x, y):
        rotulo = gerar_rotulo(self._contador)
        self._contador += 1
        self.nodes[rotulo] = (x, y)
        self.adjacency[rotulo] = []
        return rotulo

    def add_edge(self, n1, n2, peso):
        if n1 == n2:
            return False
        for vizinho, _ in self.adjacency[n1]:
            if vizinho == n2:
                return False
        self.adjacency[n1].append((n2, peso))
        self.adjacency[n2].append((n1, peso))
        return True

    def dijkstra_passo_a_passo(self, origem, destino):
        """
        Gerador didático do Algoritmo de Dijkstra.

        A cada 'yield' é produzida uma tupla com o seguinte formato:
            (tipo_evento, no_atual, no_vizinho, peso_aresta,
             distancias, predecessores, visitados, nao_visitados)

        Tipos de evento possíveis:
            "inicio_no"       -> um nó foi retirado da fila de prioridade e
                                  está prestes a ser analisado.
            "no_fechado"      -> o nó atual foi marcado como definitivamente
                                  visitado (sua menor distância é final).
            "avaliando_aresta"-> o algoritmo está verificando uma aresta
                                  específica (nó atual -> vizinho).
            "relaxamento"     -> a distância do vizinho foi MELHORADA.
            "sem_melhoria"    -> a aresta foi avaliada, mas não trouxe
                                  nenhuma melhoria (ou o vizinho já está
                                  fechado).
            "destino_alcancado" -> o nó de destino foi fechado, o algoritmo
                                  pode parar.
        """
        distancias = {no: float("inf") for no in self.nodes}
        distancias[origem] = 0
        predecessores = {no: None for no in self.nodes}

        visitados = set()
        nao_visitados = set(self.nodes.keys())

        fila_prioridade = [(0, origem)]

        while fila_prioridade:
            dist_atual, no_atual = heapq.heappop(fila_prioridade)

            if no_atual in visitados:
                continue  # entrada obsoleta na fila, ignora silenciosamente

            # --- Evento: início da análise deste nó ---
            yield (
                "inicio_no", no_atual, None, None,
                dict(distancias), dict(predecessores), set(visitados), set(nao_visitados)
            )

            # --- Fecha o nó (sua distância mínima já é definitiva) ---
            visitados.add(no_atual)
            nao_visitados.discard(no_atual)

            yield (
                "no_fechado", no_atual, None, None,
                dict(distancias), dict(predecessores), set(visitados), set(nao_visitados)
            )

            if no_atual == destino:
                yield (
                    "destino_alcancado", no_atual, None, None,
                    dict(distancias), dict(predecessores), set(visitados), set(nao_visitados)
                )
                break

            # --- Avalia cada aresta (vizinho) do nó atual ---
            for vizinho, peso in self.adjacency[no_atual]:
                yield (
                    "avaliando_aresta", no_atual, vizinho, peso,
                    dict(distancias), dict(predecessores), set(visitados), set(nao_visitados)
                )

                if vizinho in visitados:
                    yield (
                        "sem_melhoria", no_atual, vizinho, peso,
                        dict(distancias), dict(predecessores), set(visitados), set(nao_visitados)
                    )
                    continue

                nova_distancia = dist_atual + peso
                if nova_distancia < distancias[vizinho]:
                    distancias[vizinho] = nova_distancia
                    predecessores[vizinho] = no_atual
                    heapq.heappush(fila_prioridade, (nova_distancia, vizinho))

                    yield (
                        "relaxamento", no_atual, vizinho, peso,
                        dict(distancias), dict(predecessores), set(visitados), set(nao_visitados)
                    )
                else:
                    yield (
                        "sem_melhoria", no_atual, vizinho, peso,
                        dict(distancias), dict(predecessores), set(visitados), set(nao_visitados)
                    )

        self._ultimas_distancias = distancias
        self._ultimos_predecessores = predecessores

    def reconstruir_caminho(self, origem, destino):
        if self._ultimas_distancias.get(destino, float("inf")) == float("inf"):
            return float("inf"), []
        caminho = []
        no = destino
        while no is not None:
            caminho.append(no)
            no = self._ultimos_predecessores[no]
        caminho.reverse()
        return self._ultimas_distancias[destino], caminho


# ==========================================================================
# CLASSE DijkstraApp
# Interface gráfica completa: canvas, tabela, rodapé, log de execução e
# controles de simulação (manual / automático).
# ==========================================================================
class DijkstraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dijkstra - Simulador Acadêmico Passo a Passo")
        self.root.configure(bg=COR_FUNDO)
        self.root.geometry("1350x780")

        self.graph = Graph()

        # --- Estados de edição do grafo ---
        self.modo = "no"
        self.no_origem = None
        self.no_destino = None
        self.primeiro_no_aresta = None

        # --- Estados da simulação do algoritmo ---
        self.gerador_dijkstra = None
        self.simulacao_iniciada = False
        self.simulacao_concluida = False
        self.auto_play_ativo = False
        self.delay_animacao = tk.IntVar(value=DELAY_PADRAO_MS)

        # --- Referências gráficas ---
        self.itens_no = {}      # {rotulo: (id_circulo, id_texto)}
        self.itens_aresta = {}  # {(n1, n2) ordenado: (id_linha, id_texto_peso)}
        self.cor_atual_no = {}  # {rotulo: cor} -> memoriza a última cor "estável" de cada nó

        self._montar_interface()

    # ======================================================================
    # CONSTRUÇÃO DA INTERFACE
    # ======================================================================
    def _montar_interface(self):
        self._montar_barra_superior()

        area_central = tk.Frame(self.root, bg=COR_FUNDO)
        area_central.pack(side="top", fill="both", expand=True)

        self._montar_canvas(area_central)
        self._montar_tabela(area_central)
        self._montar_rodape()

    # ----------------------------------------------------------------
    # Barra superior: modos de edição + controles de simulação
    # ----------------------------------------------------------------
    def _montar_barra_superior(self):
        barra = tk.Frame(self.root, bg=COR_PAINEL)
        barra.pack(side="top", fill="x")

        linha1 = tk.Frame(barra, bg=COR_PAINEL)
        linha1.pack(side="top", fill="x")

        tk.Label(
            linha1, text="🎓 Dijkstra - Simulador", bg=COR_PAINEL, fg="white", font=FONTE_TITULO
        ).pack(side="left", padx=15, pady=(10, 5))

        self._criar_botao(linha1, "➕ Nó", lambda: self._definir_modo("no"))
        self._criar_botao(linha1, "🔗 Aresta", lambda: self._definir_modo("aresta"))
        self._criar_botao(linha1, "🔵 Origem", lambda: self._definir_modo("origem"))
        self._criar_botao(linha1, "🔴 Destino", lambda: self._definir_modo("destino"))
        self._criar_botao(linha1, "🧹 Limpar Grafo", self._limpar_grafo, cor="#7C2D12")

        self.label_modo = tk.Label(linha1, text="", bg=COR_PAINEL, fg="#CBD5E1", font=FONTE_PADRAO)
        self.label_modo.pack(side="left", padx=15)

        linha2 = tk.Frame(barra, bg=COR_PAINEL)
        linha2.pack(side="top", fill="x", pady=(0, 8))

        tk.Label(
            linha2, text="Simulação:", bg=COR_PAINEL, fg="#94A3B8", font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=(15, 5))

        self.btn_iniciar = self._criar_botao(linha2, "▶ Iniciar Simulação", self._iniciar_simulacao, cor="#0369A1")
        self.btn_proximo = self._criar_botao(linha2, "⏭ Próximo Passo", self._executar_um_passo, cor="#334155")
        self.btn_autoplay = self._criar_botao(linha2, "⏯ Auto-Play", self._alternar_autoplay, cor="#16A34A")
        self.btn_reset = self._criar_botao(linha2, "🔄 Reset Simulação", self._resetar_simulacao, cor="#B91C1C")

        self._habilitar_controles_simulacao(False)  # nada iniciado ainda

        # --- Slider de velocidade do Auto-Play ---
        frame_vel = tk.Frame(linha2, bg=COR_PAINEL)
        frame_vel.pack(side="right", padx=15)
        tk.Label(frame_vel, text="⚡", bg=COR_PAINEL, fg="#94A3B8", font=FONTE_PADRAO).pack(side="left")
        tk.Scale(
            frame_vel, from_=300, to=3000, orient="horizontal", variable=self.delay_animacao,
            length=160, showvalue=False, bg=COR_PAINEL, fg="white", troughcolor="#334155",
            highlightthickness=0, activebackground="#F97316", sliderrelief="flat"
        ).pack(side="left", padx=6)
        tk.Label(frame_vel, text="🐢 (delay do Auto-Play)", bg=COR_PAINEL, fg="#94A3B8", font=FONTE_PADRAO).pack(side="left")

        self._atualizar_status_modo()

    def _criar_botao(self, parent, texto, comando, cor="#2563EB"):
        btn = tk.Button(
            parent, text=texto, command=comando, bg=cor, fg="white", font=FONTE_PADRAO,
            relief="flat", activebackground="#1D4ED8", activeforeground="white",
            cursor="hand2", padx=10, pady=6, disabledforeground="#64748B"
        )
        btn.pack(side="left", padx=5, pady=4)
        return btn

    # ----------------------------------------------------------------
    # Canvas do grafo (esquerda)
    # ----------------------------------------------------------------
    def _montar_canvas(self, parent):
        frame_canvas = tk.Frame(parent, bg=COR_FUNDO)
        frame_canvas.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(frame_canvas, bg=COR_FUNDO, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Button-1>", self._clique_no_canvas)

    # ----------------------------------------------------------------
    # Tabela dinâmica do Dijkstra (direita)
    # ----------------------------------------------------------------
    def _montar_tabela(self, parent):
        frame_tabela = tk.Frame(parent, bg=COR_PAINEL, width=430)
        frame_tabela.pack(side="right", fill="y")
        frame_tabela.pack_propagate(False)

        tk.Label(
            frame_tabela, text="📊 Tabela de Execução", bg=COR_PAINEL, fg="white",
            font=("Segoe UI", 13, "bold")
        ).pack(pady=(15, 8))

        estilo = ttk.Style()
        estilo.theme_use("default")
        estilo.configure(
            "Custom.Treeview", background=COR_FUNDO, foreground="white",
            fieldbackground=COR_FUNDO, rowheight=30, font=FONTE_PADRAO
        )
        estilo.configure(
            "Custom.Treeview.Heading", background=COR_BORDA, foreground="white",
            font=("Segoe UI", 10, "bold")
        )
        estilo.map("Custom.Treeview", background=[("selected", "#475569")])

        colunas = ("node", "distancia", "anterior")
        self.tabela = ttk.Treeview(
            frame_tabela, columns=colunas, show="headings", style="Custom.Treeview", height=14
        )
        self.tabela.heading("node", text="Node")
        self.tabela.heading("distancia", text="Shortest Distance")
        self.tabela.heading("anterior", text="Previous Node")
        self.tabela.column("node", anchor="center", width=100)
        self.tabela.column("distancia", anchor="center", width=160)
        self.tabela.column("anterior", anchor="center", width=160)
        self.tabela.tag_configure("normal", background=COR_FUNDO)
        self.tabela.tag_configure("destaque", background=COR_TABELA_FLASH)
        self.tabela.pack(fill="x", padx=15, pady=5)

        self.label_resultado = tk.Label(
            frame_tabela, text="", bg=COR_PAINEL, fg="#4ADE80", font=("Segoe UI", 11, "bold"),
            wraplength=400, justify="left"
        )
        self.label_resultado.pack(pady=10, padx=15)

        # --- Painel de Log de Execução (parte da coluna direita) ---
        tk.Label(
            frame_tabela, text="📝 Log de Execução", bg=COR_PAINEL, fg="white",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(10, 5))

        frame_log = tk.Frame(frame_tabela, bg=COR_PAINEL)
        frame_log.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        scrollbar_log = tk.Scrollbar(frame_log)
        scrollbar_log.pack(side="right", fill="y")

        self.texto_log = tk.Text(
            frame_log, bg=COR_FUNDO, fg="#E2E8F0", font=("Consolas", 9), wrap="word",
            yscrollcommand=scrollbar_log.set, state="disabled", relief="flat", padx=8, pady=6
        )
        self.texto_log.pack(fill="both", expand=True)
        scrollbar_log.config(command=self.texto_log.yview)

        # Tags de cor para diferentes tipos de mensagem no log
        self.texto_log.tag_configure("info", foreground="#94A3B8")
        self.texto_log.tag_configure("analise", foreground="#F97316")
        self.texto_log.tag_configure("sucesso", foreground="#4ADE80")
        self.texto_log.tag_configure("aviso", foreground="#FACC15")
        self.texto_log.tag_configure("erro", foreground="#F87171")

    # ----------------------------------------------------------------
    # Rodapé: listas de visitados / não visitados
    # ----------------------------------------------------------------
    def _montar_rodape(self):
        rodape = tk.Frame(self.root, bg=COR_PAINEL_CLARO)
        rodape.pack(side="bottom", fill="x")

        self.label_visitados = tk.Label(
            rodape, text="Nós visitados: [ ]", bg=COR_PAINEL_CLARO, fg="#8B5CF6",
            font=("Segoe UI", 10, "bold"), anchor="w"
        )
        self.label_visitados.pack(fill="x", padx=15, pady=(8, 2))

        self.label_nao_visitados = tk.Label(
            rodape, text="Nós não Visitados: [ ]", bg=COR_PAINEL_CLARO, fg="#F87171",
            font=("Segoe UI", 10, "bold"), anchor="w"
        )
        self.label_nao_visitados.pack(fill="x", padx=15, pady=(2, 8))

    # ======================================================================
    # LOG DE EXECUÇÃO
    # ======================================================================
    def _log(self, mensagem, tipo="info"):
        """Adiciona uma linha ao painel de log e rola automaticamente para o final."""
        self.texto_log.config(state="normal")
        self.texto_log.insert("end", f"• {mensagem}\n", tipo)
        self.texto_log.see("end")
        self.texto_log.config(state="disabled")

    def _limpar_log(self):
        self.texto_log.config(state="normal")
        self.texto_log.delete("1.0", "end")
        self.texto_log.config(state="disabled")

    # ======================================================================
    # MODOS DE EDIÇÃO DO GRAFO (criação de nós/arestas/origem/destino)
    # ======================================================================
    def _definir_modo(self, novo_modo):
        if self.simulacao_iniciada and not self.simulacao_concluida:
            messagebox.showwarning("Aviso", "Finalize ou resete a simulação atual antes de editar o grafo.")
            return
        self.modo = novo_modo
        self.primeiro_no_aresta = None
        self._atualizar_status_modo()

    def _atualizar_status_modo(self):
        textos = {
            "no": "Modo: Adicionar Nó (clique no canvas)",
            "aresta": "Modo: Adicionar Aresta (clique em 2 nós)",
            "origem": "Modo: Definir Origem (clique no nó)",
            "destino": "Modo: Definir Destino (clique no nó)",
        }
        self.label_modo.config(text=textos.get(self.modo, ""))

    def _clique_no_canvas(self, event):
        if self.simulacao_iniciada and not self.simulacao_concluida:
            return  # bloqueia edição durante a simulação em andamento

        x, y = event.x, event.y
        no_clicado = self._encontrar_no_proximo(x, y)

        if self.modo == "no":
            if no_clicado is None:
                self._adicionar_no_visual(x, y)
            else:
                messagebox.showinfo("Aviso", "Já existe um nó nesta posição.")
        elif self.modo == "aresta":
            if no_clicado is not None:
                self._processar_clique_aresta(no_clicado)
        elif self.modo == "origem":
            if no_clicado is not None:
                self._definir_origem(no_clicado)
        elif self.modo == "destino":
            if no_clicado is not None:
                self._definir_destino(no_clicado)

    def _encontrar_no_proximo(self, x, y):
        for rotulo, (nx, ny) in self.graph.nodes.items():
            if ((nx - x) ** 2 + (ny - y) ** 2) ** 0.5 <= RAIO_NO:
                return rotulo
        return None

    def _adicionar_no_visual(self, x, y):
        rotulo = self.graph.add_node(x, y)
        circulo = self.canvas.create_oval(
            x - RAIO_NO, y - RAIO_NO, x + RAIO_NO, y + RAIO_NO,
            fill=COR_NO_PADRAO, outline="white", width=2
        )
        texto = self.canvas.create_text(x, y, text=rotulo, fill="white", font=FONTE_NO)
        self.itens_no[rotulo] = (circulo, texto)
        self.cor_atual_no[rotulo] = COR_NO_PADRAO
        self._atualizar_tabela_inicial()

    def _processar_clique_aresta(self, no_id):
        if self.primeiro_no_aresta is None:
            self.primeiro_no_aresta = no_id
            self._destacar_selecao_temporaria(no_id, True)
        else:
            no1, no2 = self.primeiro_no_aresta, no_id
            self._destacar_selecao_temporaria(no1, False)
            self.primeiro_no_aresta = None

            if no1 == no2:
                messagebox.showwarning("Erro", "Não é possível conectar um nó a ele mesmo.")
                return

            peso = simpledialog.askfloat(
                "Peso da Aresta", f"Informe o peso (custo) entre {no1} e {no2}:", minvalue=0.0
            )
            if peso is None:
                return

            if self.graph.add_edge(no1, no2, peso):
                self._desenhar_aresta(no1, no2, peso)
            else:
                messagebox.showinfo("Aviso", "Já existe uma aresta entre esses nós.")

    def _destacar_selecao_temporaria(self, no_id, ativo):
        circulo, _ = self.itens_no[no_id]
        self.canvas.itemconfig(circulo, outline="#FACC15" if ativo else "white", width=4 if ativo else 2)

    def _desenhar_aresta(self, n1, n2, peso):
        x1, y1 = self.graph.nodes[n1]
        x2, y2 = self.graph.nodes[n2]
        linha = self.canvas.create_line(x1, y1, x2, y2, fill=COR_ARESTA_PADRAO, width=2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        texto_peso = self.canvas.create_text(
            mx, my - 12, text=str(peso), fill="#E2E8F0", font=("Segoe UI", 9, "bold")
        )
        for no_id in (n1, n2):
            circulo, texto = self.itens_no[no_id]
            self.canvas.tag_raise(circulo)
            self.canvas.tag_raise(texto)
        chave = tuple(sorted((n1, n2)))
        self.itens_aresta[chave] = (linha, texto_peso)

    def _definir_origem(self, no_id):
        if self.no_origem is not None and self.no_origem != self.no_destino:
            self._colorir_no(self.no_origem, COR_NO_PADRAO)
        self.no_origem = no_id
        self._colorir_no(no_id, COR_NO_ORIGEM)
        self._atualizar_tabela_inicial()

    def _definir_destino(self, no_id):
        if self.no_destino is not None and self.no_destino != self.no_origem:
            self._colorir_no(self.no_destino, COR_NO_PADRAO)
        self.no_destino = no_id
        self._colorir_no(no_id, COR_NO_DESTINO)

    # ======================================================================
    # UTILITÁRIOS DE COR (canvas)
    # ======================================================================
    def _colorir_no(self, no_id, cor, memorizar=True):
        circulo, _ = self.itens_no[no_id]
        self.canvas.itemconfig(circulo, fill=cor)
        if memorizar:
            self.cor_atual_no[no_id] = cor

    def _colorir_aresta(self, n1, n2, cor, largura=2):
        chave = tuple(sorted((n1, n2)))
        if chave in self.itens_aresta:
            linha, _ = self.itens_aresta[chave]
            self.canvas.itemconfig(linha, fill=cor, width=largura)

    def _piscar_no(self, no_id, cor_flash, cor_final, repeticoes=3, intervalo=160):
        """
        Efeito de "piscar": alterna a cor do nó algumas vezes entre a cor de
        destaque e sua cor estável anterior, terminando fixo em 'cor_final'.
        Usado para chamar a atenção da plateia para o nó em análise no momento.
        """
        cor_base = self.cor_atual_no.get(no_id, COR_NO_PADRAO)

        def passo(n):
            if n <= 0:
                self._colorir_no(no_id, cor_final)
                return
            cor = cor_flash if n % 2 == 0 else cor_base
            self._colorir_no(no_id, cor, memorizar=False)
            self.root.after(intervalo, lambda: passo(n - 1))

        passo(repeticoes * 2)

    def _piscar_widget(self, widget, cor_flash, cor_normal, intervalo=350):
        """Flash simples de fundo em um Label (usado no rodapé) para indicar atualização."""
        widget.config(bg=cor_flash)
        self.root.after(intervalo, lambda: widget.config(bg=cor_normal))

    def _piscar_linha_tabela(self, iid, intervalo=700):
        """Destaca temporariamente uma linha da tabela que acabou de ser atualizada."""
        if self.tabela.exists(iid):
            self.tabela.item(iid, tags=("destaque",))
            self.root.after(intervalo, lambda: self.tabela.item(iid, tags=("normal",)) if self.tabela.exists(iid) else None)

    # ======================================================================
    # TABELA E RODAPÉ
    # ======================================================================
    def _atualizar_tabela_inicial(self):
        for item in self.tabela.get_children():
            self.tabela.delete(item)
        for rotulo in sorted(self.graph.nodes.keys()):
            distancia_str = "0" if rotulo == self.no_origem else "∞"
            self.tabela.insert("", "end", iid=rotulo, values=(rotulo, distancia_str, "-"), tags=("normal",))

    def _atualizar_tabela(self, distancias, predecessores, destaque=None):
        for rotulo in sorted(self.graph.nodes.keys()):
            dist = distancias.get(rotulo, float("inf"))
            dist_str = "∞" if dist == float("inf") else str(dist)
            anterior = predecessores.get(rotulo)
            anterior_str = anterior if anterior is not None else "-"
            if self.tabela.exists(rotulo):
                self.tabela.item(rotulo, values=(rotulo, dist_str, anterior_str))
            else:
                self.tabela.insert("", "end", iid=rotulo, values=(rotulo, dist_str, anterior_str), tags=("normal",))

        if destaque is not None:
            self._piscar_linha_tabela(destaque)

    def _atualizar_rodape(self, visitados, nao_visitados, flash=True):
        texto_v = ", ".join(sorted(visitados)) if visitados else ""
        texto_nv = ", ".join(sorted(nao_visitados)) if nao_visitados else ""
        self.label_visitados.config(text=f"Nós visitados: [ {texto_v} ]")
        self.label_nao_visitados.config(text=f"Nós não Visitados: [ {texto_nv} ]")
        if flash:
            self._piscar_widget(self.label_visitados, "#312E81", COR_PAINEL_CLARO)
            self._piscar_widget(self.label_nao_visitados, "#312E81", COR_PAINEL_CLARO)

    # ======================================================================
    # CONTROLE DE ESTADO DOS BOTÕES DE SIMULAÇÃO
    # ======================================================================
    def _habilitar_controles_simulacao(self, ativo):
        estado = "normal" if ativo else "disabled"
        self.btn_proximo.config(state=estado)
        self.btn_autoplay.config(state=estado)

    # ======================================================================
    # INÍCIO / RESET DA SIMULAÇÃO
    # ======================================================================
    def _iniciar_simulacao(self):
        if not self.graph.nodes:
            messagebox.showerror("Erro", "Crie ao menos um nó antes de iniciar a simulação.")
            return
        if self.no_origem is None or self.no_destino is None:
            messagebox.showerror("Erro", "Defina o nó de Origem e o nó de Destino antes de iniciar.")
            return
        if self.no_origem == self.no_destino:
            messagebox.showerror("Erro", "Origem e Destino devem ser nós diferentes.")
            return
        if len(self.graph.nodes) < 2:
            messagebox.showerror("Erro", "Crie ao menos dois nós para haver um caminho.")
            return

        self._resetar_visual_grafo()
        self._atualizar_tabela_inicial()
        self._atualizar_rodape(set(), set(self.graph.nodes.keys()), flash=False)
        self._limpar_log()
        self._log(f"Simulação iniciada. Origem = {self.no_origem} | Destino = {self.no_destino}.", "sucesso")
        self._log("Clique em 'Próximo Passo' ou 'Auto-Play' para começar a exploração.", "info")

        self.gerador_dijkstra = self.graph.dijkstra_passo_a_passo(self.no_origem, self.no_destino)
        self.simulacao_iniciada = True
        self.simulacao_concluida = False
        self.btn_iniciar.config(state="disabled")
        self._habilitar_controles_simulacao(True)

    def _resetar_simulacao(self):
        if self.auto_play_ativo:
            self._alternar_autoplay()  # garante que o auto-play pare antes de resetar

        self._resetar_visual_grafo()
        self._atualizar_tabela_inicial()
        self._atualizar_rodape(set(), set(self.graph.nodes.keys()), flash=False)
        self._limpar_log()
        self._log("Simulação resetada. O grafo foi mantido - pronto para uma nova demonstração.", "aviso")

        self.gerador_dijkstra = None
        self.simulacao_iniciada = False
        self.simulacao_concluida = False
        self.btn_iniciar.config(state="normal")
        self._habilitar_controles_simulacao(False)

    def _resetar_visual_grafo(self):
        for no_id in self.graph.nodes:
            if no_id == self.no_origem:
                self._colorir_no(no_id, COR_NO_ORIGEM)
            elif no_id == self.no_destino:
                self._colorir_no(no_id, COR_NO_DESTINO)
            else:
                self._colorir_no(no_id, COR_NO_PADRAO)
        for (n1, n2) in self.itens_aresta:
            self._colorir_aresta(n1, n2, COR_ARESTA_PADRAO, largura=2)
        self.label_resultado.config(text="")

    def _limpar_grafo(self):
        if self.simulacao_iniciada and not self.simulacao_concluida:
            messagebox.showwarning("Aviso", "Finalize ou resete a simulação antes de limpar o grafo.")
            return
        resposta = messagebox.askyesno("Confirmar", "Deseja apagar todo o grafo e começar um novo cenário?")
        if not resposta:
            return

        self.canvas.delete("all")
        self.graph = Graph()
        self.itens_no.clear()
        self.itens_aresta.clear()
        self.cor_atual_no.clear()
        self.no_origem = None
        self.no_destino = None
        self.primeiro_no_aresta = None
        self.gerador_dijkstra = None
        self.simulacao_iniciada = False
        self.simulacao_concluida = False
        self.auto_play_ativo = False

        self.label_resultado.config(text="")
        for item in self.tabela.get_children():
            self.tabela.delete(item)
        self._atualizar_rodape(set(), set(), flash=False)
        self._limpar_log()

        self.btn_iniciar.config(state="normal")
        self._habilitar_controles_simulacao(False)
        self._definir_modo("no")

    # ======================================================================
    # EXECUÇÃO PASSO A PASSO (manual ou automática)
    # ======================================================================
    def _alternar_autoplay(self):
        """Ativa ou pausa a reprodução automática dos passos do algoritmo."""
        if not self.simulacao_iniciada or self.simulacao_concluida:
            return

        self.auto_play_ativo = not self.auto_play_ativo
        if self.auto_play_ativo:
            self.btn_autoplay.config(text="⏸ Pausar", bg="#B45309")
            self.btn_proximo.config(state="disabled")  # evita cliques duplos durante o auto-play
            self._loop_autoplay()
        else:
            self.btn_autoplay.config(text="⏯ Auto-Play", bg="#16A34A")
            self.btn_proximo.config(state="normal")

    def _loop_autoplay(self):
        """Executa um passo e, se o auto-play continuar ativo, agenda o próximo."""
        if not self.auto_play_ativo or self.simulacao_concluida:
            return
        self._executar_um_passo()
        if self.auto_play_ativo and not self.simulacao_concluida:
            self.root.after(self.delay_animacao.get(), self._loop_autoplay)

    def _executar_um_passo(self):
        """
        Avança exatamente UM evento do gerador do Dijkstra, atualizando:
        canvas (cores + piscar), tabela (valores + destaque), rodapé
        (visitados/não visitados) e o painel de Log de Execução.
        """
        if not self.simulacao_iniciada or self.simulacao_concluida:
            return

        try:
            evento, no_a, no_b, peso, distancias, predecessores, visitados, nao_visitados = next(
                self.gerador_dijkstra
            )
        except StopIteration:
            self._finalizar_simulacao()
            return

        if evento == "inicio_no":
            dist_no = distancias.get(no_a, float("inf"))
            self._log(f"Analisando o nó {no_a} (distância acumulada: {dist_no})...", "analise")
            if no_a not in (self.no_origem, self.no_destino):
                self._piscar_no(no_a, COR_NO_ATUAL, COR_NO_ATUAL)
            self._atualizar_tabela(distancias, predecessores)

        elif evento == "no_fechado":
            self._log(f"Nó {no_a} marcado como visitado (fechado)!", "sucesso")
            if no_a not in (self.no_origem, self.no_destino):
                self._colorir_no(no_a, COR_NO_VISITADO)
            self._atualizar_rodape(visitados, nao_visitados)

        elif evento == "destino_alcancado":
            self._log(f"Destino {no_a} alcançado! Finalizando a busca...", "sucesso")

        elif evento == "avaliando_aresta":
            self._log(f"Verificando a aresta {no_a} → {no_b} (peso {peso})...", "analise")
            if no_b not in (self.no_origem, self.no_destino):
                self._colorir_no(no_b, COR_NO_VIZINHO_AVALIADO, memorizar=False)
            self._colorir_aresta(no_a, no_b, COR_ARESTA_AVALIANDO, largura=3)

        elif evento == "relaxamento":
            nova_dist = distancias.get(no_b)
            self._log(f"Distância de {no_b} atualizada para {nova_dist} (via {no_a})!", "sucesso")
            self._atualizar_tabela(distancias, predecessores, destaque=no_b)
            if no_b not in (self.no_origem, self.no_destino):
                self._piscar_no(no_b, "#4ADE80", self.cor_atual_no.get(no_b, COR_NO_PADRAO))

        elif evento == "sem_melhoria":
            motivo = "nó já visitado" if no_b in visitados else "sem melhoria na distância"
            self._log(f"Aresta {no_a} → {no_b} avaliada: {motivo}.", "info")
            # Restaura a cor estável do vizinho (a marcação amarela era só temporária)
            if no_b not in (self.no_origem, self.no_destino):
                self._colorir_no(no_b, self.cor_atual_no.get(no_b, COR_NO_PADRAO), memorizar=False)
            self._colorir_aresta(no_a, no_b, COR_ARESTA_PADRAO, largura=2)

    def _finalizar_simulacao(self):
        """Chamado quando o gerador se esgota: reconstrói e destaca o caminho final."""
        self.simulacao_concluida = True
        self.auto_play_ativo = False
        self.btn_autoplay.config(text="⏯ Auto-Play", bg="#16A34A")
        self._habilitar_controles_simulacao(False)

        distancia, caminho = self.graph.reconstruir_caminho(self.no_origem, self.no_destino)

        if distancia == float("inf"):
            self._log("Todas as possibilidades foram esgotadas. Não há caminho até o destino.", "erro")
            self._exibir_popup_final(sucesso=False)
            return

        for i in range(len(caminho) - 1):
            self._colorir_aresta(caminho[i], caminho[i + 1], COR_ARESTA_CAMINHO, largura=5)
        for no_id in caminho:
            if no_id not in (self.no_origem, self.no_destino):
                self._colorir_no(no_id, COR_NO_CAMINHO)

        caminho_texto = " → ".join(caminho)
        self._log(f"Caminho mais curto: {caminho_texto} | Custo total: {distancia}", "sucesso")
        self.label_resultado.config(
            text=f"✅ Caminho mais curto encontrado!\nRota: {caminho_texto}\nCusto total: {distancia}"
        )
        self._exibir_popup_final(sucesso=True, caminho=caminho_texto, custo=distancia)

    # ======================================================================
    # POPUP FINAL (alerta visual de conclusão, estilizado para a apresentação)
    # ======================================================================
    def _exibir_popup_final(self, sucesso, caminho=None, custo=None):
        popup = tk.Toplevel(self.root)
        popup.title("Resultado da Simulação")
        popup.configure(bg=COR_PAINEL)
        popup.geometry("460x260")
        popup.resizable(False, False)
        popup.grab_set()  # foca o popup (modal), ideal para apresentações

        # Centraliza o popup em relação à janela principal
        popup.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - 230
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - 130
        popup.geometry(f"+{x}+{y}")

        if sucesso:
            tk.Label(
                popup, text="🎉", bg=COR_PAINEL, font=("Segoe UI", 40)
            ).pack(pady=(20, 0))
            tk.Label(
                popup, text="Caminho Mais Curto Encontrado!", bg=COR_PAINEL, fg="#4ADE80",
                font=("Segoe UI", 15, "bold")
            ).pack(pady=(5, 15))
            tk.Label(
                popup, text=f"Trajeto:  {caminho}", bg=COR_PAINEL, fg="white", font=("Segoe UI", 12)
            ).pack()
            tk.Label(
                popup, text=f"Custo Total: {custo}", bg=COR_PAINEL, fg="#FACC15",
                font=("Segoe UI", 12, "bold")
            ).pack(pady=(5, 20))
        else:
            tk.Label(
                popup, text="⚠️", bg=COR_PAINEL, font=("Segoe UI", 40)
            ).pack(pady=(20, 0))
            tk.Label(
                popup, text="Nenhum Caminho Encontrado", bg=COR_PAINEL, fg="#F87171",
                font=("Segoe UI", 15, "bold")
            ).pack(pady=(5, 15))
            tk.Label(
                popup, text="O destino não é alcançável a partir da origem definida.",
                bg=COR_PAINEL, fg="white", font=("Segoe UI", 11), wraplength=380, justify="center"
            ).pack(pady=(5, 20))

        tk.Button(
            popup, text="Fechar", command=popup.destroy, bg="#2563EB", fg="white",
            font=FONTE_PADRAO, relief="flat", padx=20, pady=6, cursor="hand2"
        ).pack()


# ==========================================================================
# PONTO DE ENTRADA DA APLICAÇÃO
# ==========================================================================
def main():
    root = tk.Tk()
    app = DijkstraApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()