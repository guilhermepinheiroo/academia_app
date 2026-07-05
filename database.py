import sqlite3
import datetime
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "academia.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS alunos (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            nome            TEXT NOT NULL,
            telefone        TEXT,
            email           TEXT,
            plano           TEXT NOT NULL DEFAULT 'Mensal',
            valor           REAL NOT NULL DEFAULT 0,
            dia_vencimento  INTEGER NOT NULL DEFAULT 5,
            data_matricula  TEXT NOT NULL,
            ativo           INTEGER NOT NULL DEFAULT 1,
            observacoes     TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS pagamentos (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id        INTEGER NOT NULL,
            mes_referencia  TEXT NOT NULL,   -- formato 'YYYY-MM'
            data_pagamento  TEXT NOT NULL,   -- formato 'YYYY-MM-DD'
            valor_pago      REAL NOT NULL,
            FOREIGN KEY (aluno_id) REFERENCES alunos (id) ON DELETE CASCADE,
            UNIQUE (aluno_id, mes_referencia)
        )
    """)
    conn.commit()
    conn.close()

def add_aluno(nome, telefone, email, plano, valor, dia_vencimento, data_matricula, observacoes=""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO alunos (nome, telefone, email, plano, valor, dia_vencimento, data_matricula, observacoes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (nome, telefone, email, plano, valor, dia_vencimento, data_matricula, observacoes))
    conn.commit()
    novo_id = cur.lastrowid
    conn.close()
    return novo_id


def update_aluno(aluno_id, nome, telefone, email, plano, valor, dia_vencimento, data_matricula, observacoes=""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE alunos
        SET nome=?, telefone=?, email=?, plano=?, valor=?, dia_vencimento=?, data_matricula=?, observacoes=?
        WHERE id=?
    """, (nome, telefone, email, plano, valor, dia_vencimento, data_matricula, observacoes, aluno_id))
    conn.commit()
    conn.close()


def set_aluno_ativo(aluno_id, ativo: bool):
    conn = get_connection()
    conn.execute("UPDATE alunos SET ativo=? WHERE id=?", (1 if ativo else 0, aluno_id))
    conn.commit()
    conn.close()


def delete_aluno(aluno_id):
    conn = get_connection()
    conn.execute("DELETE FROM alunos WHERE id=?", (aluno_id,))
    conn.commit()
    conn.close()


def get_aluno(aluno_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM alunos WHERE id=?", (aluno_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def list_alunos(busca="", apenas_ativos=True):
    conn = get_connection()
    query = "SELECT * FROM alunos WHERE 1=1"
    params = []
    if apenas_ativos:
        query += " AND ativo=1"
    if busca:
        query += " AND (nome LIKE ? OR telefone LIKE ?)"
        termo = f"%{busca}%"
        params.extend([termo, termo])
    query += " ORDER BY nome COLLATE NOCASE ASC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_pagamento(aluno_id, mes_referencia):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM pagamentos WHERE aluno_id=? AND mes_referencia=?",
        (aluno_id, mes_referencia)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def registrar_pagamento(aluno_id, mes_referencia, valor_pago, data_pagamento=None):
    if data_pagamento is None:
        data_pagamento = datetime.date.today().isoformat()
    conn = get_connection()
    conn.execute("""
        INSERT INTO pagamentos (aluno_id, mes_referencia, data_pagamento, valor_pago)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(aluno_id, mes_referencia)
        DO UPDATE SET data_pagamento=excluded.data_pagamento, valor_pago=excluded.valor_pago
    """, (aluno_id, mes_referencia, data_pagamento, valor_pago))
    conn.commit()
    conn.close()


def remover_pagamento(aluno_id, mes_referencia):
    conn = get_connection()
    conn.execute(
        "DELETE FROM pagamentos WHERE aluno_id=? AND mes_referencia=?",
        (aluno_id, mes_referencia)
    )
    conn.commit()
    conn.close()


def historico_pagamentos(aluno_id):
    conn = get_connection()
    rows = conn.execute("""
        SELECT * FROM pagamentos
        WHERE aluno_id=?
        ORDER BY mes_referencia DESC
    """, (aluno_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def calcular_status(aluno: dict, mes_referencia: str) -> str:
    """Retorna 'pago', 'pendente' ou 'atrasado' para o aluno no mes de referencia."""
    pagamento = get_pagamento(aluno["id"], mes_referencia)
    if pagamento:
        return "pago"
    ano, mes = map(int, mes_referencia.split("-"))
    dia = min(aluno["dia_vencimento"], 28)
    vencimento = datetime.date(ano, mes, dia)
    hoje = datetime.date.today()
    return "atrasado" if vencimento < hoje else "pendente"


def mes_atual() -> str:
    hoje = datetime.date.today()
    return f"{hoje.year:04d}-{hoje.month:02d}"


def calcular_kpis(mes_referencia: str = None):
    if mes_referencia is None:
        mes_referencia = mes_atual()
    alunos = list_alunos(apenas_ativos=True)
    total = len(alunos)
    receita = 0.0
    pendentes = 0
    atrasados = 0
    for aluno in alunos:
        status = calcular_status(aluno, mes_referencia)
        if status == "pago":
            pagamento = get_pagamento(aluno["id"], mes_referencia)
            receita += pagamento["valor_pago"] if pagamento else aluno["valor"]
        elif status == "pendente":
            pendentes += 1
        else:
            atrasados += 1
    return {
        "total_alunos": total,
        "receita_mes": receita,
        "pendentes": pendentes,
        "atrasados": atrasados,
    }


def backup_database(destino_path):
    import shutil
    shutil.copy2(DB_PATH, destino_path)