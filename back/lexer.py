# lexer.py (corregido)
import ply.lex as lex

# --- Palabras reservadas ---
reservadas = {
    'INICIO': 'INICIO',
    'FIN': 'FIN',
    'SI': 'SI',
    'ENTONCES': 'ENTONCES',
    'SINO': 'SINO',
    'FIN_SI': 'FIN_SI',
    'MIENTRAS': 'MIENTRAS',
    'HACER': 'HACER',
    'FIN_MIENTRAS': 'FIN_MIENTRAS',
    'ESCRIBIR': 'ESCRIBIR'
}

# --- Lista de tokens ---
tokens = [
    'ID', 'NUMERO', 'STRING',
    'MAS', 'MENOS', 'MULT', 'DIV', 'IGUAL',
    'MAYORIGUAL', 'MENORIGUAL', 'MAYOR', 'MENOR', 'IGUALIGUAL',
    'PARENIZQ', 'PARENDER',
] + list(reservadas.values())

# ---- operadores y tokens simples ----
# definir compuestos antes que simples
t_MAYORIGUAL = r'>='
t_MENORIGUAL = r'<='
t_IGUALIGUAL = r'=='

t_MAS = r'\+'
t_MENOS = r'-'
t_MULT = r'\*'
t_DIV = r'/'
t_IGUAL = r'='
t_MAYOR = r'>'
t_MENOR = r'<'
t_PARENIZQ = r'\('
t_PARENDER = r'\)'

# ignorar espacios y tabs
t_ignore = ' \t'

# Comentarios: separamos en dos reglas (más robusto que usar '|')
def t_COMMENT_SLASH(t):
    r'//[^\n]*'
    pass

def t_COMMENT_HASH(t):
    r'\#[^\n]*'
    pass

# identificadores y palabras reservadas (acepta mayúsculas/minúsculas)
def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    v = t.value.upper()
    if v in reservadas:
        t.type = reservadas[v]
        t.value = v
    else:
        t.type = 'ID'
    return t

# numeros enteros
def t_NUMERO(t):
    r'\d+'
    try:
        t.value = int(t.value)
    except ValueError:
        t.value = 0
    return t

# string con escapes entre comillas
def t_STRING(t):
    r'"([^"\\]|\\.)*"'
    return t

# manejar saltos de línea (incluye CRLF)
def t_newline(t):
    r'(\r?\n)+'
    t.lexer.lineno += t.value.count('\n')

# manejar errores
def t_error(t):
    print(f"Caracter ilegal '{t.value[0]}' en la línea {t.lexer.lineno}")
    t.lexer.skip(1)

# Construir lexer (pon debug=True si quieres ver la construcción)
lexer = lex.lex()

# prueba rápida si ejecutas python lexer.py
if __name__ == '__main__':
    test = '''INICIO
x = 10
// este es un comentario con slash
# y este es con hash
SI x > 5 ENTONCES
  ESCRIBIR "OK"
SINO
  ESCRIBIR "NO"
FIN_SI
FIN'''
    lexer.input(test)
    for tok in lexer:
        print(tok)
