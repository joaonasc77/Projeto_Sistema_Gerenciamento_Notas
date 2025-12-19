import tkinter as tk                 # Biblioteca para criar telas e janelas (interface gráfica)
from tkinter import ttk, messagebox  # ttk = widgets modernos / messagebox = mensagens na tela
import pymysql                       # Biblioteca para conectar no banco MySQL
import bcrypt                        # Biblioteca para criptografar a senha

# FUNÇÃO DE CONEXÃO COM O BANCO
def conectar():
    # Aqui fazemos a conexão com o banco MySQL
    # Sempre que precisar salvar, buscar ou apagar, usamos essa função
    return pymysql.connect(
        host="localhost",
        user="root",
        password="123456",
        database="gerenciamento_notas",
        cursorclass=pymysql.cursors.DictCursor  # Faz o banco retornar como dicionário (mais fácil de usar)
    )

# CLASSE PRINCIPAL DA TELA
class TelaSecretaria:
    def __init__(self, root):
        self.root = root
        self.root.title("Painel da Secretária")   # Nome da janela
        self.root.geometry("700x500")             # Tamanho da janela
        self.root.configure(bg="#f4f4f4")         # Cor de fundo

        self.criar_interface()                    # Chama a função que cria a interface

    # FUNÇÃO QUE MONTA A INTERFACE
    def criar_interface(self):

        # Título da tela
        tk.Label(self.root, text="Secretária", font=("Arial", 16, "bold"), bg="#f4f4f4").pack(pady=10)

        # Moldura branca onde ficam os campos
        frame_campos = tk.Frame(self.root, bg="#ffffff", bd=2, relief="solid")
        frame_campos.pack(pady=10, padx=10, fill="x")

        # CAMPOS DE TEXTO
        # Cada campo tem um label (nome) e uma caixa de texto (Entry)

        tk.Label(frame_campos, text="Nome: ", bg="#ffffff").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.nome_entry = tk.Entry(frame_campos, width=40)
        self.nome_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_campos, text="CPF: ", bg="#ffffff").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.cpf_entry = tk.Entry(frame_campos, width=40)
        self.cpf_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(frame_campos, text="E-mail: ", bg="#ffffff").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.email_entry = tk.Entry(frame_campos, width=40)
        self.email_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(frame_campos, text="Senha: ", bg="#ffffff").grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.senha_entry = tk.Entry(frame_campos, show="*", width=40)
        self.senha_entry.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(frame_campos, text="Tipo de Usuário: ", bg="#ffffff").grid(row=4, column=0, padx=5, pady=5, sticky="w")

        # ComboBox com tipos de usuários
        # O tipo precisa ser exatamente igual ao ENUM do banco
        self.tipo_combo = ttk.Combobox(frame_campos, values=["Aluno(a)", "Professor(a)"], state="readonly")
        self.tipo_combo.grid(row=4, column=1, padx=5, pady=5)

        # BOTÕES
        frame_botoes = tk.Frame(self.root, bg="#f4f4f4")
        frame_botoes.pack(pady=10)

        # Cada botão chama uma função
        tk.Button(frame_botoes, text="Cadastrar", command=self.cadastrar_usuario,
                  bg="#4CAF50", fg="white", width=12).grid(row=0, column=0, padx=5)

        tk.Button(frame_botoes, text="Listar", command=self.listar_usuarios,
                  bg="#2196F3", fg="white", width=12).grid(row=0, column=1, padx=5)

        tk.Button(frame_botoes, text="Alterar", command=self.alterar_usuario,
                  bg="#FFC107", fg="black", width=12).grid(row=0, column=2, padx=5)

        tk.Button(frame_botoes, text="Excluir", command=self.excluir_usuario,
                  bg="#F44336", fg="white", width=12).grid(row=0, column=3, padx=5)

        # TABELA
        # Aqui mostra todos os usuários cadastrados
        self.tabela = ttk.Treeview(self.root, columns=("id", "nome", "cpf", "email", "tipo"), show="headings")

        # Nome das colunas
        for col in ("id", "nome", "cpf", "email", "tipo"):
            self.tabela.heading(col, text=col.capitalize())

        self.tabela.pack(fill="both", expand=True, padx=10, pady=10)

        # Quando clicar na tabela = chama a função selecionar_usuario
        self.tabela.bind("<ButtonRelease-1>", self.selecionar_usuario)

    # FUNÇÃO PARA CADASTRAR USUÁRIO NO BANCO
    def cadastrar_usuario(self):
        # Pegando os dados digitados
        nome = self.nome_entry.get().strip()
        cpf = self.cpf_entry.get().strip()
        email = self.email_entry.get().strip()
        senha = self.senha_entry.get().strip()
        tipo = self.tipo_combo.get()

        # Verifica se todos os campos foram preenchidos
        if not nome or not cpf or not email or not senha or not tipo:
            messagebox.showwarning("Aviso", "Preencha todos os campos!")
            return
        
        # Criptografa a senha antes de salvar no banco
        senha_hash = bcrypt.hashpw(senha.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        try:
            conexao = conectar()
            cursor = conexao.cursor()

            # SQL para inserir o usuário
            sql = "INSERT INTO usuarios (nome, cpf, email, senha, tipo) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(sql, (nome, cpf, email, senha_hash, tipo))
            conexao.commit()

            messagebox.showinfo("Sucesso", f"{tipo} cadastrado com sucesso!")

            self.limpar_campos()   # Limpa os campos
            self.listar_usuarios() # Atualiza a tabela

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao cadastrar: {e}")
        finally:
            conexao.close()

    # FUNÇÃO PARA LISTAR TODOS OS USUÁRIOS NA TABELA
    def listar_usuarios(self):
        # Limpa a tabela antes de preencher
        for i in self.tabela.get_children():
            self.tabela.delete(i)

        conexao = conectar()
        cursor = conexao.cursor()

        # Busca todos usuários do tipo Aluno ou Professor
        cursor.execute("SELECT * FROM usuarios WHERE tipo IN ('Aluno(a)', 'Professor(a)')")

        # Insere na tabela linha por linha
        for row in cursor.fetchall():
            self.tabela.insert("", "end", values=(row["id"], row["nome"], row["cpf"], row["email"], row["tipo"]))

        conexao.close()

    # FUNÇÃO PARA PEGAR O USUÁRIO CLIQUE NA TABELA
    def selecionar_usuario(self, event):
        item = self.tabela.selection()

        if not item:
            return

        dados = self.tabela.item(item[0], "values")

        # Guarda o ID para alterar ou excluir
        self.id_selecionado = dados[0]

        # Preenche os campos com os dados do usuário selecionado
        self.nome_entry.delete(0, tk.END)
        self.nome_entry.insert(0, dados[1])

        self.cpf_entry.delete(0, tk.END)
        self.cpf_entry.insert(0, dados[2])

        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, dados[3])

        self.tipo_combo.set(dados[4])

    # FUNÇÃO PARA ALTERAR DADOS DO USUÁRIO
    def alterar_usuario(self):
        # Só pode alterar se tiver selecionado alguém
        if not hasattr(self, "id_selecionado"):
            messagebox.showwarning("Aviso", "Selecione um usuário na lista para alterar.")
            return

        nome = self.nome_entry.get().strip()
        cpf = self.cpf_entry.get().strip()
        email = self.email_entry.get().strip()
        tipo = self.tipo_combo.get()

        try:
            conexao = conectar()
            cursor = conexao.cursor()

            sql = "UPDATE usuarios SET nome=%s, cpf=%s, email=%s, tipo=%s WHERE id=%s"
            cursor.execute(sql, (nome, cpf, email, tipo, self.id_selecionado))
            conexao.commit()

            messagebox.showinfo("Sucesso", "Dados alterados com sucesso!")

            self.limpar_campos()
            self.listar_usuarios()

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao alterar: {e}")
        finally:
            conexao.close()

    # FUNÇÃO PARA EXCLUIR UM USUÁRIO
    def excluir_usuario(self):
        if not hasattr(self, "id_selecionado"):         #Verifica se o objeto possui o atributo específico, retorna True ou False
            messagebox.showwarning("Aviso", "Selecione um usuário para excluir.")
            return

        confirmar = messagebox.askyesno("Confirmação", "Tem certeza que deseja excluir este usuário?")
        if not confirmar:
            return

        try:
            conexao = conectar()
            cursor = conexao.cursor()

            sql = "DELETE FROM usuarios WHERE id=%s"
            cursor.execute(sql, (self.id_selecionado,))
            conexao.commit()

            messagebox.showinfo("Sucesso", "Usuário excluído com sucesso!")

            self.limpar_campos()
            self.listar_usuarios()

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao excluir: {e}")
        finally:
            conexao.close()

    # FUNÇÃO PARA LIMPAR OS CAMPOS
    def limpar_campos(self):
        self.nome_entry.delete(0, tk.END)
        self.cpf_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.senha_entry.delete(0, tk.END)
        self.tipo_combo.set("")
        self.id_selecionado = None

# EXECUÇÃO DO PROGRAMA
if __name__ == "_main_":
    root = tk.Tk()         # Cria a janela
    app = TelaSecretaria(root)  
    root.mainloop()        # Mantém a janela aberta