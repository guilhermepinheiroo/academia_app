import csv
import datetime
import tkinter as tk
from tkinter import (
    filedialog,
    messagebox,
    BOTH,
    LEFT,
    RIGHT,
    EW,
    W,
    E,
    YES,
    END,
    CENTER,
    VERTICAL,
    HORIZONTAL,
    NSEW,
    TOP,
    BOTTOM,
    X,
    Y,
    S,
)

import ttkbootstrap as tb

import database as db

STATUS_LABEL = {"pago": "Pago", "pendente": "Pendente", "atrasado": "Atrasado"}
STATUS_COLOR = {"pago": "#3B7A4C", "pendente": "#B8811C", "atrasado": "#B23B26"}

PLANOS = ["Mensal", "Trimestral", "Semestral", "Anual"]


def fmt_moeda(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_data_br(iso):
    if not iso:
        return "-"
    try:
        d = datetime.date.fromisoformat(iso)
        return d.strftime("%d/%m/%Y")
    except ValueError:
        return iso


def mes_nome(mes_referencia):
    ano, mes = map(int, mes_referencia.split("-"))
    meses = [
        "janeiro",
        "fevereiro",
        "março",
        "abril",
        "maio",
        "junho",
        "julho",
        "agosto",
        "setembro",
        "outubro",
        "novembro",
        "dezembro",
    ]
    return f"{meses[mes-1]} de {ano}"


class AlunoDialog(tb.Toplevel):
    def __init__(self, master, aluno=None, on_save=None):
        super().__init__(master)
        self.on_save = on_save
        self.aluno = aluno
        self.title("Editar aluno" if aluno else "Novo aluno")
        self.resizable(False, False)
        self.grab_set()

        pad = {"padx": 16, "pady": 6}
        frame = tb.Frame(self, padding=20)
        frame.pack(fill=BOTH, expand=YES)

        tb.Label(frame, text="Nome completo *", font=("Segoe UI", 10, "bold")).grid(
            row=0, column=0, columnspan=2, sticky=W, pady=(0, 2)
        )
        self.var_nome = tk.StringVar(value=aluno["nome"] if aluno else "")
        tb.Entry(frame, textvariable=self.var_nome, width=42).grid(
            row=1, column=0, columnspan=2, sticky=EW, pady=(0, 10)
        )

        tb.Label(frame, text="Telefone").grid(row=2, column=0, sticky=W)
        tb.Label(frame, text="E-mail").grid(row=2, column=1, sticky=W)
        self.var_tel = tk.StringVar(value=aluno["telefone"] if aluno else "")
        self.var_email = tk.StringVar(value=aluno["email"] if aluno else "")
        tb.Entry(frame, textvariable=self.var_tel, width=20).grid(
            row=3, column=0, sticky=EW, padx=(0, 8), pady=(0, 10)
        )
        tb.Entry(frame, textvariable=self.var_email, width=20).grid(
            row=3, column=1, sticky=EW, pady=(0, 10)
        )

        tb.Label(frame, text="Plano").grid(row=4, column=0, sticky=W)
        tb.Label(frame, text="Valor da mensalidade (R$) *").grid(
            row=4, column=1, sticky=W
        )
        self.var_plano = tk.StringVar(value=aluno["plano"] if aluno else PLANOS[0])
        tb.Combobox(
            frame,
            textvariable=self.var_plano,
            values=PLANOS,
            state="readonly",
            width=18,
        ).grid(row=5, column=0, sticky=EW, padx=(0, 8), pady=(0, 10))
        self.var_valor = tk.StringVar(value=str(aluno["valor"]) if aluno else "")
        tb.Entry(frame, textvariable=self.var_valor, width=20).grid(
            row=5, column=1, sticky=EW, pady=(0, 10)
        )

        tb.Label(frame, text="Dia de vencimento (1-28) *").grid(
            row=6, column=0, sticky=W
        )
        tb.Label(frame, text="Data de matrícula (AAAA-MM-DD) *").grid(
            row=6, column=1, sticky=W
        )
        self.var_venc = tk.StringVar(
            value=str(aluno["dia_vencimento"]) if aluno else "5"
        )
        tb.Spinbox(frame, from_=1, to=28, textvariable=self.var_venc, width=18).grid(
            row=7, column=0, sticky=EW, padx=(0, 8), pady=(0, 10)
        )
        self.var_matricula = tk.StringVar(
            value=(
                aluno["data_matricula"] if aluno else datetime.date.today().isoformat()
            )
        )
        tb.Entry(frame, textvariable=self.var_matricula, width=20).grid(
            row=7, column=1, sticky=EW, pady=(0, 10)
        )

        tb.Label(frame, text="Observações").grid(
            row=8, column=0, columnspan=2, sticky=W
        )
        self.txt_obs = tk.Text(frame, height=3, width=42, font=("Segoe UI", 9))
        self.txt_obs.grid(row=9, column=0, columnspan=2, sticky=EW, pady=(0, 14))
        if aluno and aluno.get("observacoes"):
            self.txt_obs.insert("1.0", aluno["observacoes"])

        btn_frame = tb.Frame(frame)
        btn_frame.grid(row=10, column=0, columnspan=2, sticky=E)
        tb.Button(
            btn_frame,
            text="Cancelar",
            bootstyle="secondary-outline",
            command=self.destroy,
        ).pack(side=LEFT, padx=(0, 8))
        tb.Button(
            btn_frame, text="Salvar aluno", bootstyle="success", command=self.salvar
        ).pack(side=LEFT)

        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

    def salvar(self):
        nome = self.var_nome.get().strip()
        if not nome:
            messagebox.showwarning(
                "Campo obrigatório", "Informe o nome do aluno.", parent=self
            )
            return
        try:
            valor = float(self.var_valor.get().replace(",", "."))
            if valor < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Valor inválido",
                "Informe um valor de mensalidade válido (ex: 150.00).",
                parent=self,
            )
            return
        try:
            dia_venc = int(self.var_venc.get())
            if not (1 <= dia_venc <= 28):
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Dia inválido",
                "O dia de vencimento deve ser um número entre 1 e 28.",
                parent=self,
            )
            return
        try:
            data_matricula = datetime.date.fromisoformat(
                self.var_matricula.get().strip()
            ).isoformat()
        except ValueError:
            messagebox.showwarning(
                "Data inválida",
                "Use o formato AAAA-MM-DD para a data de matrícula.",
                parent=self,
            )
            return

        dados = dict(
            nome=nome,
            telefone=self.var_tel.get().strip(),
            email=self.var_email.get().strip(),
            plano=self.var_plano.get(),
            valor=valor,
            dia_vencimento=dia_venc,
            data_matricula=data_matricula,
            observacoes=self.txt_obs.get("1.0", "end").strip(),
        )

        if self.aluno:
            db.update_aluno(self.aluno["id"], **dados)
        else:
            db.add_aluno(**dados)

        if self.on_save:
            self.on_save()
        self.destroy()


class HistoricoDialog(tb.Toplevel):
    def __init__(self, master, aluno):
        super().__init__(master)
        self.title(f"Histórico de pagamentos — {aluno['nome']}")
        self.geometry("460x360")
        self.grab_set()

        frame = tb.Frame(self, padding=16)
        frame.pack(fill=BOTH, expand=YES)

        tb.Label(frame, text=aluno["nome"], font=("Segoe UI", 12, "bold")).pack(
            anchor=W
        )
        tb.Label(
            frame,
            text=f"Plano {aluno['plano']} · {fmt_moeda(aluno['valor'])}/mês",
            bootstyle="secondary",
        ).pack(anchor=W, pady=(0, 10))

        cols = ("mes", "data_pagamento", "valor_pago")
        tree = tb.Treeview(
            frame, columns=cols, show="headings", height=10, bootstyle="success"
        )
        tree.heading("mes", text="Mês")
        tree.heading("data_pagamento", text="Pago em")
        tree.heading("valor_pago", text="Valor")
        tree.column("mes", width=140)
        tree.column("data_pagamento", width=110)
        tree.column("valor_pago", width=100, anchor=E)
        tree.pack(fill=BOTH, expand=YES)

        historico = db.historico_pagamentos(aluno["id"])
        if not historico:
            tb.Label(
                frame, text="Nenhum pagamento registrado ainda.", bootstyle="secondary"
            ).pack(pady=10)
        for p in historico:
            tree.insert(
                "",
                END,
                values=(
                    mes_nome(p["mes_referencia"]).capitalize(),
                    fmt_data_br(p["data_pagamento"]),
                    fmt_moeda(p["valor_pago"]),
                ),
            )

        tb.Button(
            frame, text="Fechar", bootstyle="secondary-outline", command=self.destroy
        ).pack(anchor=E, pady=(10, 0))


class DashboardWindow(tb.Toplevel):
    REFRESH_MS = 30_000

    def __init__(self, master, mes_referencia):
        super().__init__(master)
        self.mes_referencia = mes_referencia
        self.title("Dashboard — Controle de Academia")
        self.geometry("1000x650")
        self.minsize(760, 520)
        self.configure(bg="#211E19")
        self._fullscreen = False
        self._refresh_job = None
        self._clock_job = None

        self.protocol("WM_DELETE_WINDOW", self.fechar)
        self.bind("<F11>", self._toggle_fullscreen)
        self.bind("<Escape>", self._sair_fullscreen)

        self._montar()
        self._tick_clock()
        self._agendar_refresh()

    def _montar(self):
        header = tb.Frame(self, padding=(30, 24, 30, 10), bootstyle="dark")
        header.pack(fill=X)
        left = tb.Frame(header, bootstyle="dark")
        left.pack(side=LEFT)
        tb.Label(
            left,
            text="PAINEL DE MENSALIDADES",
            bootstyle="secondary",
            font=("Segoe UI", 11, "bold"),
            background="#211E19",
            foreground="#9A968A",
        ).pack(anchor=W)
        tb.Label(
            left,
            text="Controle da Academia",
            font=("Segoe UI", 26, "bold"),
            background="#211E19",
            foreground="#FFFFFF",
        ).pack(anchor=W)

        right = tb.Frame(header, bootstyle="dark")
        right.pack(side=RIGHT, anchor=E)
        self.lbl_clock = tb.Label(
            right,
            text="",
            font=("Segoe UI", 16, "bold"),
            background="#211E19",
            foreground="#FFFFFF",
        )
        self.lbl_clock.pack(anchor=E)
        tb.Label(
            right,
            text="Tela somente leitura · F11 tela cheia · Esc sair",
            font=("Segoe UI", 9),
            background="#211E19",
            foreground="#9A968A",
        ).pack(anchor=E)

        kpi_frame = tb.Frame(self, padding=(30, 10, 30, 16), bootstyle="dark")
        kpi_frame.pack(fill=X)
        self.kpi_labels = {}
        specs = [
            ("total_alunos", "Alunos ativos", "primary"),
            ("receita_mes", "Recebido no mês", "success"),
            ("pendentes", "Pendentes", "warning"),
            ("atrasados", "Atrasados", "danger"),
        ]
        for i, (key, label, style) in enumerate(specs):
            card = tb.Frame(kpi_frame, bootstyle=style, padding=1)
            card.grid(row=0, column=i, sticky=EW, padx=(0 if i == 0 else 10, 0))
            inner = tb.Frame(card, padding=18, bootstyle="dark")
            inner.pack(fill=BOTH, expand=YES)
            tb.Label(
                inner,
                text=label.upper(),
                font=("Segoe UI", 10, "bold"),
                background="#211E19",
                foreground="#9A968A",
            ).pack(anchor=W)
            value_lbl = tb.Label(
                inner,
                text="0",
                font=("Segoe UI", 34, "bold"),
                background="#211E19",
                bootstyle=style,
            )
            value_lbl.pack(anchor=W)
            self.kpi_labels[key] = value_lbl
            kpi_frame.columnconfigure(i, weight=1)

        listas_frame = tb.Frame(self, padding=(30, 6, 30, 24), bootstyle="dark")
        listas_frame.pack(fill=BOTH, expand=YES)
        listas_frame.columnconfigure(0, weight=1)
        listas_frame.columnconfigure(1, weight=1)
        listas_frame.rowconfigure(1, weight=1)

        tb.Label(
            listas_frame,
            text="⚠  ALUNOS ATRASADOS",
            font=("Segoe UI", 11, "bold"),
            background="#211E19",
            foreground="#B23B26",
        ).grid(row=0, column=0, sticky=W, pady=(0, 6))
        tb.Label(
            listas_frame,
            text="⏳  PENDENTES ESTE MÊS",
            font=("Segoe UI", 11, "bold"),
            background="#211E19",
            foreground="#B8811C",
        ).grid(row=0, column=1, sticky=W, padx=(20, 0), pady=(0, 6))

        self.tree_atrasados = tb.Treeview(
            listas_frame,
            columns=("nome", "valor"),
            show="headings",
            bootstyle="danger",
            height=8,
        )
        self.tree_pendentes = tb.Treeview(
            listas_frame,
            columns=("nome", "valor"),
            show="headings",
            bootstyle="warning",
            height=8,
        )
        for tree in (self.tree_atrasados, self.tree_pendentes):
            tree.heading("nome", text="Aluno")
            tree.heading("valor", text="Valor")
            tree.column("nome", width=220, anchor=W)
            tree.column("valor", width=100, anchor=E)

        self.tree_atrasados.grid(row=1, column=0, sticky=NSEW, padx=(0, 20))
        self.tree_pendentes.grid(row=1, column=1, sticky=NSEW, padx=(20, 0))

    def _toggle_fullscreen(self, event=None):
        self._fullscreen = not self._fullscreen
        self.attributes("-fullscreen", self._fullscreen)

    def _sair_fullscreen(self, event=None):
        self._fullscreen = False
        self.attributes("-fullscreen", False)

    def _tick_clock(self):
        if not self.winfo_exists():
            return
        agora = datetime.datetime.now()
        self.lbl_clock.configure(text=agora.strftime("%H:%M:%S  ·  %d/%m/%Y"))
        self._clock_job = self.after(1000, self._tick_clock)

    def _agendar_refresh(self):
        if not self.winfo_exists():
            return
        self.atualizar()
        self._refresh_job = self.after(self.REFRESH_MS, self._agendar_refresh)

    def atualizar(self):
        if not self.winfo_exists():
            return
        kpis = db.calcular_kpis(self.mes_referencia)
        self.kpi_labels["total_alunos"].configure(text=str(kpis["total_alunos"]))
        self.kpi_labels["receita_mes"].configure(text=fmt_moeda(kpis["receita_mes"]))
        self.kpi_labels["pendentes"].configure(text=str(kpis["pendentes"]))
        self.kpi_labels["atrasados"].configure(text=str(kpis["atrasados"]))

        alunos = db.list_alunos(apenas_ativos=True)
        self.tree_atrasados.delete(*self.tree_atrasados.get_children())
        self.tree_pendentes.delete(*self.tree_pendentes.get_children())
        for a in alunos:
            status = db.calcular_status(a, self.mes_referencia)
            if status == "atrasado":
                self.tree_atrasados.insert(
                    "", END, values=(a["nome"], fmt_moeda(a["valor"]))
                )
            elif status == "pendente":
                self.tree_pendentes.insert(
                    "", END, values=(a["nome"], fmt_moeda(a["valor"]))
                )

    def fechar(self):
        if self._refresh_job:
            self.after_cancel(self._refresh_job)
        if self._clock_job:
            self.after_cancel(self._clock_job)
        if isinstance(self.master, App):
            self.master.dashboard_window = None
        self.destroy()


class App(tb.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("Controle de Academia — Alunos & Mensalidades")
        self.geometry("1080x680")
        self.minsize(920, 560)

        self.var_busca = tk.StringVar()
        self.var_filtro_status = tk.StringVar(value="Todos")
        self.mes_referencia = db.mes_atual()
        self.dashboard_window = None

        self._montar_menu()
        self._montar_header()
        self._montar_kpis()
        self._montar_toolbar()
        self._montar_tabela()
        self._montar_statusbar()

        self.var_busca.trace_add("write", lambda *_: self.atualizar())
        self.var_filtro_status.trace_add("write", lambda *_: self.atualizar())

        self.atualizar()

    def _montar_menu(self):
        menubar = tk.Menu(self)

        menu_arquivo = tk.Menu(menubar, tearoff=0)
        menu_arquivo.add_command(
            label="Fazer backup do banco de dados...", command=self.fazer_backup
        )
        menu_arquivo.add_command(
            label="Exportar relatório de inadimplentes (CSV)...",
            command=self.exportar_inadimplentes,
        )
        menu_arquivo.add_separator()
        menu_arquivo.add_command(label="Sair", command=self.destroy)
        menubar.add_cascade(label="Arquivo", menu=menu_arquivo)

        menu_janela = tk.Menu(menubar, tearoff=0)
        menu_janela.add_command(
            label="Abrir dashboard em outra tela", command=self.abrir_dashboard
        )
        menubar.add_cascade(label="Janela", menu=menu_janela)

        menu_ajuda = tk.Menu(menubar, tearoff=0)
        menu_ajuda.add_command(label="Sobre", command=self.mostrar_sobre)
        menubar.add_cascade(label="Ajuda", menu=menu_ajuda)

        self.config(menu=menubar)

    def _montar_header(self):
        frame = tb.Frame(self, padding=(24, 18, 24, 6))
        frame.pack(fill=X)
        left = tb.Frame(frame)
        left.pack(side=LEFT, fill=X, expand=YES)
        tb.Label(
            left,
            text="GESTÃO DE ALUNOS & MENSALIDADES",
            bootstyle="secondary",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor=W)
        tb.Label(left, text="Controle da Academia", font=("Segoe UI", 22, "bold")).pack(
            anchor=W
        )
        tb.Button(
            frame,
            text="📺  Abrir dashboard em outra tela",
            bootstyle="info-outline",
            command=self.abrir_dashboard,
        ).pack(side=RIGHT, anchor=S, pady=(0, 4))

    def _montar_kpis(self):
        frame = tb.Frame(self, padding=(24, 10, 24, 10))
        frame.pack(fill=X)
        self.kpi_cards = {}
        specs = [
            ("total_alunos", "Alunos ativos", "primary"),
            ("receita_mes", "Recebido no mês", "success"),
            ("pendentes", "Pendentes", "warning"),
            ("atrasados", "Atrasados", "danger"),
        ]
        for i, (key, label, style) in enumerate(specs):
            card = tb.Frame(frame, bootstyle=style, padding=1)
            card.grid(row=0, column=i, sticky=EW, padx=(0 if i == 0 else 8, 0))
            inner = tb.Frame(card, padding=14)
            inner.pack(fill=BOTH, expand=YES)
            tb.Label(
                inner,
                text=label.upper(),
                font=("Segoe UI", 8, "bold"),
                bootstyle="secondary",
            ).pack(anchor=W)
            value_lbl = tb.Label(
                inner, text="0", font=("Segoe UI", 20, "bold"), bootstyle=style
            )
            value_lbl.pack(anchor=W)
            self.kpi_cards[key] = value_lbl
            frame.columnconfigure(i, weight=1)

    def _montar_toolbar(self):
        frame = tb.Frame(self, padding=(24, 4, 24, 8))
        frame.pack(fill=X)

        tb.Entry(frame, textvariable=self.var_busca, width=32).pack(side=LEFT)
        tb.Label(
            frame,
            text="  Buscar por nome ou telefone",
            bootstyle="secondary",
            font=("Segoe UI", 8),
        ).pack(side=LEFT, padx=(0, 16))

        tb.Combobox(
            frame,
            textvariable=self.var_filtro_status,
            values=["Todos", "Pago", "Pendente", "Atrasado"],
            state="readonly",
            width=14,
        ).pack(side=LEFT, padx=(0, 16))

        tb.Button(
            frame, text="+ Novo aluno", bootstyle="success", command=self.novo_aluno
        ).pack(side=RIGHT)

    def _montar_tabela(self):
        frame = tb.Frame(self, padding=(24, 0, 24, 10))
        frame.pack(fill=BOTH, expand=YES)

        cols = ("nome", "telefone", "plano", "valor", "vencimento", "status")
        self.tree = tb.Treeview(
            frame, columns=cols, show="headings", bootstyle="primary", height=14
        )
        headers = {
            "nome": "Aluno",
            "telefone": "Telefone",
            "plano": "Plano",
            "valor": "Mensalidade",
            "vencimento": "Vencimento",
            "status": "Status do mês",
        }
        widths = {
            "nome": 220,
            "telefone": 130,
            "plano": 100,
            "valor": 110,
            "vencimento": 100,
            "status": 120,
        }
        for c in cols:
            self.tree.heading(c, text=headers[c])
            self.tree.column(
                c,
                width=widths[c],
                anchor=W if c in ("nome", "telefone", "plano") else CENTER,
            )

        vsb = tb.Scrollbar(
            frame, orient=VERTICAL, command=self.tree.yview, bootstyle="round"
        )
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side=LEFT, fill=BOTH, expand=YES)
        vsb.pack(side=LEFT, fill=Y)

        for status, color in STATUS_COLOR.items():
            self.tree.tag_configure(status, foreground=color)

        self.tree.bind("<Double-1>", lambda e: self.editar_aluno())

        actions = tb.Frame(self, padding=(24, 0, 24, 16))
        actions.pack(fill=X)
        tb.Button(
            actions,
            text="Marcar / desfazer pagamento",
            bootstyle="success-outline",
            command=self.toggle_pagamento,
        ).pack(side=LEFT, padx=(0, 8))
        tb.Button(
            actions,
            text="Histórico",
            bootstyle="info-outline",
            command=self.ver_historico,
        ).pack(side=LEFT, padx=(0, 8))
        tb.Button(
            actions,
            text="Editar",
            bootstyle="secondary-outline",
            command=self.editar_aluno,
        ).pack(side=LEFT, padx=(0, 8))
        tb.Button(
            actions,
            text="Excluir",
            bootstyle="danger-outline",
            command=self.excluir_aluno,
        ).pack(side=LEFT)

    def _montar_statusbar(self):
        frame = tb.Frame(self, padding=(24, 4, 24, 10))
        frame.pack(fill=X, side=BOTTOM)
        self.lbl_status = tb.Label(
            frame, text="", bootstyle="secondary", font=("Segoe UI", 8)
        )
        self.lbl_status.pack(side=LEFT)
        tb.Label(
            frame,
            text=f"Banco de dados: {db.DB_PATH}",
            bootstyle="secondary",
            font=("Segoe UI", 8),
        ).pack(side=RIGHT)

    def aluno_selecionado(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo(
                "Selecione um aluno", "Selecione um aluno na tabela primeiro."
            )
            return None
        aluno_id = int(sel[0])
        return db.get_aluno(aluno_id)

    def novo_aluno(self):
        AlunoDialog(self, aluno=None, on_save=self.atualizar)

    def editar_aluno(self):
        aluno = self.aluno_selecionado()
        if aluno:
            AlunoDialog(self, aluno=aluno, on_save=self.atualizar)

    def excluir_aluno(self):
        aluno = self.aluno_selecionado()
        if not aluno:
            return
        if messagebox.askyesno(
            "Confirmar exclusão",
            f'Excluir "{aluno["nome"]}"? Isso também apaga o histórico de pagamentos dele.\n\nEssa ação não pode ser desfeita.',
        ):
            db.delete_aluno(aluno["id"])
            self.atualizar()

    def toggle_pagamento(self):
        aluno = self.aluno_selecionado()
        if not aluno:
            return
        pagamento = db.get_pagamento(aluno["id"], self.mes_referencia)
        if pagamento:
            db.remover_pagamento(aluno["id"], self.mes_referencia)
        else:
            db.registrar_pagamento(aluno["id"], self.mes_referencia, aluno["valor"])
        self.atualizar()

    def ver_historico(self):
        aluno = self.aluno_selecionado()
        if aluno:
            HistoricoDialog(self, aluno)

    def abrir_dashboard(self):
        if self.dashboard_window is not None and self.dashboard_window.winfo_exists():
            self.dashboard_window.deiconify()
            self.dashboard_window.lift()
            self.dashboard_window.focus_force()
            return
        self.dashboard_window = DashboardWindow(
            self, mes_referencia=self.mes_referencia
        )

    def fazer_backup(self):
        destino = filedialog.asksaveasfilename(
            defaultextension=".db",
            filetypes=[("Banco de dados SQLite", "*.db")],
            initialfile=f"academia_backup_{datetime.date.today().isoformat()}.db",
            title="Salvar backup do banco de dados",
        )
        if destino:
            db.backup_database(destino)
            messagebox.showinfo("Backup concluído", f"Backup salvo em:\n{destino}")

    def exportar_inadimplentes(self):
        destino = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            initialfile=f"inadimplentes_{self.mes_referencia}.csv",
            title="Exportar relatório de inadimplentes",
        )
        if not destino:
            return
        alunos = db.list_alunos(apenas_ativos=True)
        linhas = []
        for a in alunos:
            status = db.calcular_status(a, self.mes_referencia)
            if status == "atrasado":
                linhas.append(
                    [
                        a["nome"],
                        a["telefone"],
                        fmt_moeda(a["valor"]),
                        f"dia {a['dia_vencimento']}",
                    ]
                )
        with open(destino, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["Nome", "Telefone", "Mensalidade", "Vencimento"])
            writer.writerows(linhas)
        messagebox.showinfo(
            "Relatório exportado",
            f"{len(linhas)} aluno(s) em atraso exportado(s) para:\n{destino}",
        )

    def mostrar_sobre(self):
        messagebox.showinfo(
            "Sobre",
            "Controle de Academia — Alunos & Mensalidades\n\n"
            "Sistema de desktop para gestão de alunos e cobrança de mensalidades.\n"
            "Dados armazenados localmente em banco SQLite (academia.db).",
        )

    def atualizar(self):
        # KPIs
        kpis = db.calcular_kpis(self.mes_referencia)
        self.kpi_cards["total_alunos"].configure(text=str(kpis["total_alunos"]))
        self.kpi_cards["receita_mes"].configure(text=fmt_moeda(kpis["receita_mes"]))
        self.kpi_cards["pendentes"].configure(text=str(kpis["pendentes"]))
        self.kpi_cards["atrasados"].configure(text=str(kpis["atrasados"]))

        # Tabela
        self.tree.delete(*self.tree.get_children())
        busca = self.var_busca.get().strip()
        alunos = db.list_alunos(busca=busca, apenas_ativos=True)

        filtro = self.var_filtro_status.get()
        filtro_map = {"Pago": "pago", "Pendente": "pendente", "Atrasado": "atrasado"}

        visiveis = 0
        for a in alunos:
            status = db.calcular_status(a, self.mes_referencia)
            if filtro != "Todos" and filtro_map.get(filtro) != status:
                continue
            visiveis += 1
            self.tree.insert(
                "",
                END,
                iid=str(a["id"]),
                values=(
                    a["nome"],
                    a["telefone"] or "-",
                    a["plano"],
                    fmt_moeda(a["valor"]),
                    f"dia {a['dia_vencimento']}",
                    STATUS_LABEL[status],
                ),
                tags=(status,),
            )

        self.lbl_status.configure(
            text=f"{visiveis} de {len(alunos)} aluno(s) exibido(s)   ·   Mês de referência: {mes_nome(self.mes_referencia)}"
        )

        # Mantem a tela do dashboard (se aberta) sincronizada com qualquer mudança
        if self.dashboard_window is not None and self.dashboard_window.winfo_exists():
            self.dashboard_window.atualizar()


if __name__ == "__main__":
    db.init_db()
    app = App()
    app.mainloop()
