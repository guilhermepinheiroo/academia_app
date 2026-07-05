# Controle de Academia — Alunos & Mensalidades

Sistema de computador para controlar alunos e o pagamento das
mensalidades da academia. Roda **offline**, sem precisar de internet, e guarda
tudo em um banco de dados real (SQLite) dentro da própria pasta do programa.

## O que o sistema faz

- Cadastro completo de alunos (nome, telefone, e-mail, plano, valor da
  mensalidade, dia de vencimento, data de matrícula, observações)
- Painel com indicadores: alunos ativos, valor recebido no mês, pendentes e
  atrasados
- Marcar/desfazer pagamento do mês com um clique
- Histórico completo de pagamentos por aluno
- Busca por nome/telefone e filtro por status (Pago / Pendente / Atrasado)
- Editar e excluir alunos
- Backup do banco de dados em um clique (Arquivo → Fazer backup)
- Exportar relatório de inadimplentes em CSV (abre no Excel)

## Instalação

1. Instale o **Python 3.10 ou mais recente** (se ainda não tiver):
   https://www.python.org/downloads/

2. Copie a pasta `academia_app` para o seu computador (ex: Área de
   Trabalho).

3. Abra o **Prompt de Comando** (Windows) ou **Terminal** (Mac), entre na
   pasta e instale a única dependência do programa:

   ```
   cd Desktop\academia_app
   pip install -r requirements.txt
   ```

## Como usar

Depois de instalado, para abrir o programa basta rodar:

```
python app.py
```

Dica: no Windows, você pode criar um atalho que executa esse comando (ou um
arquivo `.bat` com o conteúdo `python app.py`) e colocar na Área de Trabalho,
para abrir com um duplo clique, sem precisar digitar nada.

## Onde ficam os dados

Tudo é salvo no arquivo `academia.db`, criado automaticamente dentro da pasta
`academia_app` na primeira vez que o programa roda. Esse arquivo é o seu banco
de dados — **faça backups regularmente** pelo menu Arquivo → Fazer backup do
banco de dados, e guarde a cópia em outro lugar (pendrive, nuvem, etc).

## Estrutura do projeto

```
academia_app/
├── app.py            → interface gráfica (o que você vê na tela)
├── database.py        → banco de dados e regras de negócio
├── requirements.txt   → dependência necessária (ttkbootstrap)
├── academia.db         → criado automaticamente (seus dados)
└── README.md
```
