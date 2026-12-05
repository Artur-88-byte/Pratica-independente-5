"""AULA 5 — Prática independente: arquivos, regex e exceções.
Cinco cenários do slide 29 de aula-5 (1).pdf.
Execute: python 04_aula5_arquivos_regex_excecoes.py
"""
import csv, json, re
from pathlib import Path
from datetime import datetime

PASTA = Path("dados_aula5")
PASTA.mkdir(exist_ok=True)

class DadoInvalidoError(Exception):
    """Exceção personalizada para dados inválidos."""

def criar_exemplos():
    with open(PASTA/"clientes.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["nome","email","cpf"]); w.writeheader()
        w.writerows([
            {"nome":"Ana Silva","email":"ana@email.com","cpf":"529.982.247-25"},
            {"nome":"Bruno Costa","email":"bruno@email","cpf":"111.222.333-44"}])
    (PASTA/"app.log").write_text(
        "2026-12-01 10:15:20 192.168.0.10 INFO iniciou\n"
        "2026-12-01 10:16:02 10.0.0.5 ERROR falha de conexão\n"
        "2026-12-01 10:17:45 172.16.1.20 WARNING memória alta\n",encoding="utf-8")
    (PASTA/"notas.txt").write_text("Ana;8.5\nBruno;7.0\nCarla;nota_invalida\n",encoding="utf-8")
    with open(PASTA/"estoque.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["produto","categoria","quantidade","preco"]); w.writeheader()
        w.writerows([
            {"produto":"Mouse","categoria":"Perifericos","quantidade":12,"preco":45.90},
            {"produto":"Teclado","categoria":"Perifericos","quantidade":7,"preco":120},
            {"produto":"Monitor","categoria":"Video","quantidade":4,"preco":899}])

def email_ok(s):
    return re.fullmatch(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",s) is not None

def cpf_ok(cpf):
    n=re.sub(r"\D","",cpf)
    if len(n)!=11 or n==n[0]*11: return False
    s=sum(int(n[i])*(10-i) for i in range(9)); d1=(s*10%11)%10
    s=sum(int(n[i])*(11-i) for i in range(10)); d2=(s*10%11)%10
    return n[-2:]==f"{d1}{d2}"

def cadastro_clientes():
    print("\n1) CADASTRO DE CLIENTES")
    validos=[]; rejeitados=[]
    try:
        with open(PASTA/"clientes.csv",newline="",encoding="utf-8") as f:
            for c in csv.DictReader(f):
                if not email_ok(c["email"]): rejeitados.append(c["nome"]+": email inválido")
                elif not cpf_ok(c["cpf"]): rejeitados.append(c["nome"]+": CPF inválido")
                else: validos.append(c)
    except FileNotFoundError: print("CSV não encontrado.")
    except (KeyError,csv.Error) as e: print(f"Erro no CSV: {e}")
    else:
        with open(PASTA/"clientes_validos.json","w",encoding="utf-8") as f:
            json.dump(validos,f,ensure_ascii=False,indent=4)
        print(f"{len(validos)} cliente(s) válido(s) salvo(s) em JSON.")
        for x in rejeitados: print("Rejeitado:",x)
    finally: print("Cadastro finalizado.")

def analise_log():
    print("\n2) ANÁLISE DE LOG")
    ips=set(); datas=set(); erros=[]
    try:
        with open(PASTA/"app.log",encoding="utf-8") as f:
            for linha in f:
                ips.update(re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b",linha))
                m=re.search(r"\d{4}-\d{2}-\d{2}",linha)
                if m: datas.add(m.group())
                if re.search(r"\bERROR\b",linha): erros.append(linha.strip())
    except FileNotFoundError: print("Log não encontrado.")
    else:
        texto=(f"RESUMO DO LOG\nIPs: {', '.join(sorted(ips))}\n"
               f"Datas: {', '.join(sorted(datas))}\nErros: {len(erros)}\n"+
               "\n".join(erros))
        (PASTA/"resumo_log.txt").write_text(texto,encoding="utf-8"); print(texto)
    finally: print("Análise finalizada.")

def validar_formulario(telefone,data,cep):
    if not re.fullmatch(r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}",telefone):
        raise DadoInvalidoError("Telefone inválido.")
    if not re.fullmatch(r"\d{2}/\d{2}/\d{4}",data):
        raise DadoInvalidoError("Data deve ser DD/MM/AAAA.")
    try: datetime.strptime(data,"%d/%m/%Y")
    except ValueError: raise DadoInvalidoError("Data inexistente.")
    if not re.fullmatch(r"\d{5}-?\d{3}",cep):
        raise DadoInvalidoError("CEP inválido.")
    return True

def validador_formulario():
    print("\n3) VALIDADOR DE FORMULÁRIO")
    for dados in [("(98) 91234-5678","05/12/2026","65000-000"),
                  ("123","31/02/2026","123")]:
        try: validar_formulario(*dados)
        except DadoInvalidoError as e: print("Reprovado:",e)
        else: print("Formulário válido:",dados)
        finally: print("Validação concluída.")

def processar_notas():
    print("\n4) PROCESSADOR DE NOTAS")
    notas=[]; problemas=[]
    try:
        with open(PASTA/"notas.txt",encoding="utf-8") as f:
            for i,linha in enumerate(f,1):
                try:
                    nome,valor=linha.strip().split(";"); nota=float(valor)
                    if not 0<=nota<=10: raise DadoInvalidoError("Nota fora de 0 a 10.")
                    notas.append((nome,nota))
                except (ValueError,DadoInvalidoError) as e: problemas.append(f"Linha {i}: {e}")
    except FileNotFoundError: print("Arquivo de notas não encontrado.")
    else:
        media=sum(n for _,n in notas)/len(notas) if notas else 0
        texto=f"RELATÓRIO DE NOTAS\nMédia: {media:.2f}\n"
        texto+="\n".join(f"{nome}: {nota:.1f}" for nome,nota in notas)
        texto+="\nProblemas:\n"+"\n".join(problemas)
        (PASTA/"relatorio_notas.txt").write_text(texto,encoding="utf-8"); print(texto)
    finally: print("Processamento finalizado.")

def sistema_estoque():
    print("\n5) SISTEMA DE ESTOQUE")
    try:
        with open(PASTA/"estoque.csv",newline="",encoding="utf-8") as f:
            produtos=[x for x in csv.DictReader(f) if x["categoria"].casefold()=="perifericos"]
        if not produtos: raise DadoInvalidoError("Categoria sem produtos.")
    except FileNotFoundError: print("Estoque não encontrado.")
    except DadoInvalidoError as e: print(e)
    else:
        linhas=[f"{x['produto']}: {x['quantidade']} un. — R$ {float(x['preco']):.2f}" for x in produtos]
        texto="RELATÓRIO DE ESTOQUE\n"+"\n".join(linhas)
        (PASTA/"relatorio_estoque.txt").write_text(texto,encoding="utf-8"); print(texto)
    finally: print("Consulta encerrada.")

if __name__=="__main__":
    criar_exemplos()
    cadastro_clientes(); analise_log(); validador_formulario(); processar_notas(); sistema_estoque()
    print(f"Arquivos gerados na pasta: {PASTA.resolve()}")
