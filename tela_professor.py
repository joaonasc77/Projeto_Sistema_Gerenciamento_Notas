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

#Faz o banco de dados retornar como dicionário
cursor = db.cursor(pymysql.cursors.DictCursor)

#Função que abre a tela do professor
def abrir_tela_professor(usuario):
    janela = tk.Toplevel()          #cria uma nova janela secundária
    janela.title(f"Bem-vindo, {usuario['nome']}")
    janela.geometry("800x400")

    #Buscar disciplina do professor
    cursor.execute("""
        SELECT id, nome 
        FROM disciplinas 
        WHERE professor_id = %s         
    """, (usuario['id'],))
    disciplina = cursor.fetchone()

    #Verifica se o professor está cadastrado em uma disciplina
    if not disciplina:
        messagebox.showerror("Erro", "Nenhuma disciplina encontrada para este professor.")
        janela.destroy()
        return

    #Label com saudação personalizada
    tk.Label(janela, text=f"Bem-vindo, {usuario['nome']}!", font=("Poppins", 14)).pack(pady=10)

    #Frame da tabela = conteiner para organizar elementos da tela (widgets, botões, tabelas, labels, etc)
    frame_tabela = tk.Frame(janela)
    frame_tabela.pack(pady=10)

    #Tabela de Notas
    colunas = ["Alunos", "Nota Trabalho", "Nota Prova", "Nota Final"]
    for i, texto in enumerate(colunas):
        tk.Label(frame_tabela, text=texto, font=("Poppins", 10), width=20).grid(row=0, column=i)

    #Buscar alunos matriculados na disciplina
    cursor.execute("""
        SELECT
            usuarios.id AS aluno_id,
            usuarios.nome AS aluno_nome,
            notas.nota_trabalho,
            notas.nota_prova
        FROM matriculas
        JOIN alunos ON matriculas.aluno_id = alunos.id
        JOIN usuarios ON alunos.id = usuarios.id
        LEFT JOIN notas ON notas.aluno_id = alunos.id AND notas.disciplina_id = matriculas.disciplina_id            
        WHERE matriculas.disciplina_id = %s
    """, (disciplina["id"],))
    #LEFT JOIN traz todos os alunos matriculados na disciplina, mesmo que ainda não tenham nenhuma nota cadastrada
    #Usando apenas o JOIN o banco de dados retornaria apenas os alunos que já possuem notas cadastradas

    alunos = cursor.fetchall()

    #Lista que irá guardar campos para lançar notas
    guardar_notas = []

    #Preenchendo a tabela
    for i, aluno in enumerate(alunos, start=1):
        tk.Label(frame_tabela, text=aluno["aluno_nome"], width=20).grid(row=i, column=0)

        entry_trabalho = tk.Entry(frame_tabela, width=20)
        entry_trabalho.grid(row=i, column=1)

        if aluno["nota_trabalho"] is not None:
            entry_trabalho.insert(0, aluno["nota_trabalho"])

        entry_prova = tk.Entry(frame_tabela, width=20)
        entry_prova.grid(row=i, column=2)

        if aluno["nota_prova"] is not None:
            entry_prova.insert(0, aluno["nota_prova"])

        #calcular nota final (soma)
        if aluno["nota_trabalho"] is not None and aluno["nota_prova"] is not None:
            soma = aluno["nota_trabalho"] + aluno["nota_prova"]
            soma = round(soma, 2)
            nota_final_label = tk.Label(frame_tabela, text=str(soma), width=20)
        else:
            nota_final_label = tk.Label(frame_tabela, text="-", width=20)

        nota_final_label.grid(row=i, column=3)

        #Guardar os componentes para usar depois
        guardar_notas.append({
            "aluno_id": aluno["aluno_id"],
            "nota_trabalho": entry_trabalho,
            "nota_prova": entry_prova,
            "media_label": nota_final_label
        })

    #Função para lançar notas
    def lancar_notas():
        houve_erro = False      #Variável pra saber se algum aluno teve problema para lançar as notas, caso haja erro o programa não salva os dados, faz rollback e desfaz as alterações

        #Tratar erros de sistemas (banco, conexão, SQL)
        try:
            for campo in guardar_notas:
                #Captura algum erro inesperado, caso o professor digite as notas e não sejam o valor correto, que seria o uso de números de 0 a 5
                try:
                    nota_trabalho = float(campo["nota_trabalho"].get())
                    nota_prova = float(campo["nota_prova"].get())

                    #Verifica se as notas são válidas
                    if not (0 <= nota_trabalho <= 5) or not (0 <= nota_prova <= 5):
                        messagebox.showerror("Erro", "As notas devem estar entre 0 e 5.")
                        houve_erro = True
                        continue

                    #Soma das notas
                    soma = round(nota_trabalho + nota_prova, 2)
                    campo["media_label"].config(text=str(soma))

                    #Busca a matrícula do aluno na disciplina
                    cursor.execute("""
                        SELECT id FROM matriculas
                        WHERE aluno_id = %s AND disciplina_id = %s
                    """, (campo["aluno_id"], disciplina["id"]))

                    matricula = cursor.fetchone()

                    if not matricula:
                        messagebox.showerror("Erro", "Aluno não cadastrado na disciplina.")
                        houve_erro = True
                        continue
                    
                    #Verifica se já existe nota no banco
                    cursor.execute("""
                        SELECT id FROM notas
                        WHERE aluno_id = %s AND disciplina_id = %s
                    """, (campo["aluno_id"], disciplina["id"]))

                    nota_existente = cursor.fetchone()

                    if nota_existente:
                        cursor.execute("""
                            UPDATE notas
                            SET nota_trabalho = %s, nota_prova = %s
                            WHERE id = %s
                        """, (nota_trabalho, nota_prova, nota_existente["id"]))
                    else:
                        cursor.execute("""
                            INSERT INTO notas 
                                (aluno_id, disciplina_id, professor_id, nota_trabalho, nota_prova, matricula_id)
                            VALUES (%s, %s, %s, %s, %s, %s)
                        """, (
                            campo["aluno_id"],
                            disciplina["id"],
                            usuario["id"],
                            nota_trabalho,
                            nota_prova,
                            matricula["id"]
                        ))

                except ValueError:
                    messagebox.showerror("Erro", "Digite apenas números válidos.")
                    houve_erro = True
                    continue

            if not houve_erro:
                db.commit()
                messagebox.showinfo("Sucesso!", "Notas lançadas com sucesso!")
            else:
                db.rollback()       #Não lança as notas caso haja erro

        except Exception as e:
            db.rollback()  #O rollback cancela as mudanças e volta ao banco de dados ao estado original
            messagebox.showerror("Erro inesperado!", f"Ocorreu um erro: {e}")

    #Botão lançar notas
    tk.Button(janela, text="Lançar Notas", command=lancar_notas, font=("Poppins, 12"), width=20).pack(pady=10)

    #Função logout
    def sair():
        janela.destroy()
        try:
            from login import janela_login
            janela_login.deiconify()
        except Exception as e:
            messagebox.showinfo("Logout", f"Logout realizado!\n({e})")

    tk.Button(janela, text="Sair", command=sair, font=("Poppins, 12"), width=20).pack(pady=5)
