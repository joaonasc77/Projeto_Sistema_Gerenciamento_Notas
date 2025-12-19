import tkinter as tk
from tkinter import messagebox
import pymysql

#Conexão com o banco de dados
db = pymysql.connect(
    host="localhost",
    user="root",
    password="123456",
    database="gerenciamento_notas"
)

cursor = db.cursor(pymysql.cursors.DictCursor)

#Função que irá abrir a tela do aluno, recebendo o usuário criado na tela de login (dicionário com os dados do aluno)
def abrir_area_aluno(usuario, janela_login):

    #Esconde a janela de login sem destruir ela
    janela_login.withdraw()

    #Cria a janela principal da área do aluno
    janela_aluno = tk.Toplevel()
    janela_aluno.title("Área do Aluno")
    janela_aluno.geometry("800x400")
    janela_aluno.configure(bg="#ECE4B7")

    saudacao = tk.Label(janela_aluno, text=f"Bem-Vindo(a) {usuario['nome']}!", font=("Poppins", 16))
    saudacao.pack(pady=10)

    #Frame onde a tabela ficará
    frame_principal = tk.Frame(janela_aluno, bg="white", bd=2, relief="ridge")
    frame_principal.pack(padx=20, pady=10, fill="both", expand=True)

    titulo_notas = tk.Label(frame_principal, text="Suas Notas", font=("Poppins", 14, "bold"), bg="white")
    titulo_notas.pack(pady=10)

    #Frame da tabela
    tabela = tk.Frame(frame_principal, bg="white")
    tabela.pack()

    #Cabeçalhos da tabela
    cabecalhos = ["Disciplina", "Trabalho", "Prova", "Total"]
    for i, texto in enumerate(cabecalhos):
        tk.Label(tabela, text=texto, bg="#dddddd",font=("Arial", 12, "bold"), width=18, pady=5).grid(row=0, column=i, padx=1, pady=1)

    cursor.execute("""
        SELECT d.nome AS disciplina, n.nota_trabalho, n.nota_prova
        FROM notas n
        JOIN disciplinas d ON n.disciplina_id = d.id
        WHERE n.aluno_id = %s
    """, (usuario['id'],))

    notas = cursor.fetchall()

    #Caso exista notas cadastradas, exibe linha por linha
    if notas:
        for i, nota in enumerate(notas, start=1):
            nota_final = nota['nota_trabalho'] + nota['nota_prova']

            tk.Label(tabela, text=nota['disciplina'], bg="white", font=("Poppins", 11), width=18).grid(row=i, column=0)
            tk.Label(tabela, text=nota['nota_trabalho'], bg="white", font=("Poppins", 11), width=18).grid(row=i, column=1)
            tk.Label(tabela, text=nota['nota_prova'], bg="white", font=("Poppins", 11), width=18).grid(row=i, column=2)
            tk.Label(tabela, text=nota_final, bg="white", font=("Poppins", 11, "bold"), width=18).grid(row=i, column=3)
    else:
        tk.Label(janela_aluno, text="Suas notas ainda não foram cadastradas.").pack()

    #Botão para sair e voltar ao login
    tk.Button(janela_aluno, text="Sair", font=("Poppins", 12), width=12, pady=5, command=lambda: fechar_janela(janela_aluno, janela_login)).pack(pady=10)

#Fecha a janela atual do aluno e reabre a janela de login
def fechar_janela(tela, janela_login):
    tela.destroy()
    janela_login.deiconify()
