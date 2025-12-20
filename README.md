# 📚 Sistema de Gerenciamento de Notas de Alunos

Projeto desenvolvido em **Python** como trabalho acadêmico para a disciplina **Desenvolvimento Rápido de Aplicações em Python**, utilizando **MySQL** como banco de dados e **Tkinter** para a interface gráfica.

O sistema realiza o gerenciamento de notas de alunos, com **autenticação**, **controle de acesso por perfil** e **redirecionamento automático de telas**, conforme especificado pelo professor.

---

## 🎯 Objetivo do Projeto

Desenvolver um sistema capaz de:
- Gerenciar usuários (alunos, professores e secretariado)
- Permitir o lançamento e a visualização de notas
- Controlar permissões de acesso conforme o tipo de usuário

---

## 👥 Níveis de Usuários

O sistema possui **três níveis de usuários**, cada um com permissões específicas:

### 🏢 Secretariado
- Cadastrar **alunos** e **professores**
- Listar usuários cadastrados
- Alterar dados de usuários
- Excluir usuários do sistema

### 👨‍🏫 Professor
- Visualizar os alunos vinculados à sua disciplina
- Lançar notas de **trabalhos** e **provas**
- Alterar notas já cadastradas
- Visualizar a nota final (soma das avaliações)

### 🎓 Aluno
- Visualizar apenas as **suas próprias notas**
- Não possui permissão para alterar dados

---

## 🛠️ Tecnologias Utilizadas

- **Python**
- **Tkinter** (Interface gráfica)
- **MySQL** (Banco de dados)
- **PyMySQL** (Conexão com o MySQL)
- **bcrypt** (Criptografia de senhas)

---

## 📝 Observações

- Projeto desenvolvido com fins acadêmicos  
- Estrutura modular, com cada tela em um arquivo separado  
- Controle de permissões garante segurança e organização  

---

## 👨‍💻 Autores

Projeto desenvolvido em grupo como trabalho acadêmico.
