import tkinter as tk
from tkinter import messagebox
import bcrypt
import pymysql
from tela_professor import abrir_tela_professor #importa a tela do professor
from secretaria import TelaSecretaria           #importa a tela da secretária
from tela_aluno import abrir_area_aluno         #importa a tela do aluno

db = pymysql.connect(
    host="localhost",
    user="root",
    password="123456",
    database="gerenciamento_notas"
)

#Faz o banco de dados retornar como dicionário
cursor = db.cursor(pymysql.cursors.DictCursor)

def verificar_login():
    id = int(entrada_usuario.get())
    senha = entrada_senha.get()

    if not id and not senha:
        messagebox.showwarning("Erro no login", "Campos não informados")
    elif not id:
        messagebox.showwarning("Erro no login"," Matrícula não informada!")
    elif not senha:
        messagebox.showwarning("Erro no login", "Senha não informada!")

    cursor.execute("SELECT * FROM usuarios WHERE id = %s", (id,))
    
    #Retorna uma linha por vez, para ganhar processamento
    usuario = cursor.fetchone()

    if not usuario:
        messagebox.showerror("Erro", "Usuário inexistente!")
        return

    #Verificar senha usando bcrypt
    if bcrypt.checkpw(senha.encode('utf-8'), usuario['senha'].encode('utf-8')):
        if usuario['tipo'] == 'Aluno(a)':
            abrir_area_aluno(usuario, janela_login)
        elif usuario['tipo'] == 'Professor(a)':
            janela_login.withdraw()         #esconde a tela de login
            abrir_tela_professor(usuario)
        elif usuario['tipo'] == 'Secretario(a)':   
            janela_login.withdraw()
            nova_janela = tk.Toplevel()
            TelaSecretaria(nova_janela)
        else:
            messagebox.showinfo("Info", f"Login realizado! Usuário tipo: {usuario['tipo']}")
    else:
        messagebox.showerror("Erro", "Senha incorreta!")

def mostrar_senha():
    if var_mostrar.get():
        entrada_senha.config(show="")
    else:
        entrada_senha.config(show="*")

#Interface Gráfica
janela_login = tk.Tk()
janela_login.title("Sistema de Gerenciamento de Notas")
janela_login.geometry("400x400")

tk.Label(janela_login,text="Matrícula: ").pack(pady=5)
entrada_usuario = tk.Entry(janela_login)
entrada_usuario.pack(pady=5)

tk.Label(janela_login,text="Senha: ").pack(pady=5)
entrada_senha = tk.Entry(janela_login,show="*")
entrada_senha.pack(pady=5)

var_mostrar = tk.BooleanVar()
check_mostrar = tk.Checkbutton(janela_login, text="Mostrar senha", variable=var_mostrar, command=mostrar_senha)
check_mostrar.pack(pady=5)

tk.Button(janela_login, text="Entrar", command=verificar_login).pack(pady=10)

janela_login.mainloop()