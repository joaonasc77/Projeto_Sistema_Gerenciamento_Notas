import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import mysql.connector 
import bcrypt

def conectar():
    return mysql.connector.connect(
        host = 'localhost',
        user = 'root',
        password = '123456',
        database = 'gerenciamento_notas'
    )

def limpar_campos():
    entrada_nome.delete(0,tk.END)       #Apaga desde o início do campo de texto até o final
    entrada_cpf.delete(0,tk.END)
    entrada_email.delete(0,tk.END)
    entrada_senha.delete(0,tk.END)
    combo_opcoes.set('')

def cadastrar_usuario():
    nome = entrada_nome.get().strip()
    cpf = entrada_cpf.get()
    email = entrada_email.get().strip()
    senha = entrada_senha.get()
    tipo = combo_opcoes.get()

    if not nome or not cpf or not email or not senha or not tipo:
        messagebox.showwarning("Aviso","Campo sem Preenchimento!")
        return
    
    senha_hash = bcrypt.hashpw(senha.encode('utf-8'),bcrypt.gensalt())

    try:
        conexao = conectar()
        cursor = conexao.cursor()

        sql = "INSERT INTO usuarios(nome, cpf, email, senha, tipo) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(sql,(nome,cpf,email,senha_hash,tipo))
        conexao.commit()

        messagebox.showinfo("Confirmado!","Cadastro feito com sucesso!")
        limpar_campos()
        cursor.close()
        conexao.close()
    except mysql.connector.Error as erro:
        messagebox.showerror("Erro!",erro)

#Janela
janela = tk.Tk()
janela.title("Cadastro de Usuário")
janela.geometry("500x380")

#Nome
tk.Label(janela, text="Nome: ").pack(pady=(10,0))
entrada_nome = tk.Entry(janela, width=40)
entrada_nome.pack()

#CPF
tk.Label(janela, text="CPF: ").pack(pady=(10,0))
entrada_cpf = tk.Entry(janela, width=40)
entrada_cpf.pack()

#Email
tk.Label(janela, text="E-mail: ").pack(pady=(10,0))
entrada_email = tk.Entry(janela, width=40)
entrada_email.pack()

#Senha
tk.Label(janela, text="Senha:").pack(pady=(10,0))
entrada_senha = tk.Entry(janela,show="*",width=40)
entrada_senha.pack()

#Tipo de usuário
tk.Label(janela, text="Tipo de usuário:").pack(pady=(10,0))
opcoes = ['Secretario(a)','Aluno(a)','Professor(a)']
combo_opcoes = ttk.Combobox(janela,values=opcoes, state="readonly")
combo_opcoes.pack()

#Botão para cadastrar
botao_cadastrar = tk.Button(janela,text="Cadastrar", command=cadastrar_usuario)
botao_cadastrar.pack(pady=20)

janela.mainloop()