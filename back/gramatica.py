# gramatica.py
import ply.yacc as yacc
from lexer import tokens, lexer

precedence = (
    ('left', 'IGUALIGUAL', 'MAYOR', 'MENOR', 'MAYORIGUAL', 'MENORIGUAL'),
    ('left', 'MAS', 'MENOS'),
    ('left', 'MULT', 'DIV'),
    ('right', 'UMINUS'),
)

def p_programa(p):
    '''programa : INICIO sentencias FIN
                | INICIO FIN'''
    if len(p) == 4:
        p[0] = p[2]
    else:
        p[0] = ''

def p_sentencias(p):
    '''sentencias : sentencias sentencia
                  | sentencia'''
    if len(p) == 3:
        p[0] = f"{p[1]}\n{p[2]}"
    else:
        p[0] = p[1]

def p_sentencia_asignacion(p):
    'sentencia : ID IGUAL expresion'
    p[0] = f"{p[1]} = {p[3]}"

def p_sentencia_escribir(p):
    'sentencia : ESCRIBIR expresion'
    p[0] = f"print({p[2]})"

def p_sentencia_si(p):
    '''sentencia : SI expresion ENTONCES sentencias FIN_SI
                 | SI expresion ENTONCES sentencias SINO sentencias FIN_SI'''
    
    if len(p) == 6:
        bloque = p[4].replace('\n', '\n    ')
        p[0] = f"if {p[2]}:\n    {bloque}"
    else:
        bloque_verdad = p[4].replace('\n', '\n    ')
        bloque_falso = p[6].replace('\n', '\n    ')
        p[0] = f"if {p[2]}:\n    {bloque_verdad}\nelse:\n    {bloque_falso}"

def p_sentencia_mientras(p):
    'sentencia : MIENTRAS expresion HACER sentencias FIN_MIENTRAS'
    bloque = p[4].replace('\n', '\n    ')
    p[0] = f"while {p[2]}:\n    {bloque}"

def p_expresion_binaria(p):
    '''expresion : expresion MAS expresion
                 | expresion MENOS expresion
                 | expresion MULT expresion
                 | expresion DIV expresion
                 | expresion MAYOR expresion
                 | expresion MENOR expresion
                 | expresion MAYORIGUAL expresion
                 | expresion MENORIGUAL expresion
                 | expresion IGUALIGUAL expresion'''
    p[0] = f"({p[1]} {p[2]} {p[3]})"

def p_expresion_uminus(p):
    'expresion : MENOS expresion %prec UMINUS'
    p[0] = f"(-{p[2]})"

def p_expresion_paren(p):
    'expresion : PARENIZQ expresion PARENDER'
    p[0] = f"({p[2]})"

def p_expresion_valor(p):
    '''expresion : ID
                 | NUMERO
                 | STRING'''
    p[0] = str(p[1])

def p_error(p):
    if p:
        lineno = getattr(p, 'lineno', '?')
        raise SyntaxError(f"Error en la línea {lineno}: token inesperado '{p.value}'")
    else:
        raise SyntaxError("Error: fin de archivo inesperado.")

parser = yacc.yacc()

def compilar_codigo(codigo):
    codigo = codigo.replace('\r\n', '\n').replace('\r', '\n')
    lexer.lineno = 1
    resultado = parser.parse(codigo, lexer=lexer)
    return resultado if resultado else ''
