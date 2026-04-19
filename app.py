import re
from itertools import product
import pandas as pd
import streamlit as st

def extraer_variables(expr):
    return sorted(set(re.findall(r'\b[A-Z]\b', expr.upper())))

def convertir_expresion(expr):
    expr = expr.upper()
    # Reemplazos estratégicos para que Python lo entienda
    expr = expr.replace('XOR', ' ^ ')
    expr = expr.replace('AND', ' and ')
    expr = expr.replace('OR', ' or ')
    expr = expr.replace('NOT', ' not ')
    return " ".join(expr.split())

def generar_tabla(expr):
    variables = extraer_variables(expr)
    if not variables:
        raise ValueError("⚠️ No hay variables. Usa letras de la A a la Z (ej. A AND B).")
    
    expr_py = convertir_expresion(expr)
    n = len(variables)
    combinaciones = list(product([True, False], repeat=n))
    
    filas = []
    for combo in combinaciones:
        valores = {var: val for var, val in zip(variables, combo)}
        try:
            res = eval(expr_py, {"__builtins__": None}, valores)
            filas.append([1 if v else 0 for v in combo] + [1 if res else 0])
        except Exception:
            raise ValueError(f"❌ Error de sintaxis: Revisa el orden de los operadores en '{expr}'.")
    
    return pd.DataFrame(filas, columns=variables + ["Resultado"])

def main():
    st.set_page_config(page_title="Calculadora Lógica", layout="centered")
    st.title("🧮 Calculadora de Tablas de Verdad")

    if "expr" not in st.session_state:
        st.session_state.expr = ""

    def agregar_texto(texto):
        if st.session_state.expr and not st.session_state.expr.endswith(" ") and texto not in [")"]:
            st.session_state.expr += " "
        st.session_state.expr += texto

    # --- CORRECCIÓN DE BOTONES ---
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.write("**Variables**")
        v_cols = st.columns(3)
        if v_cols[0].button("A"): agregar_texto("A")
        if v_cols[1].button("B"): agregar_texto("B")
        if v_cols[2].button("C"): agregar_texto("C")
    
    with c2:
        st.write("**Operadores**")
        o_cols = st.columns(2)
        if o_cols[0].button("AND"): agregar_texto("AND")
        if o_cols[1].button("OR"): agregar_texto("OR")
        if o_cols[0].button("XOR"): agregar_texto("XOR")
        if o_cols[1].button("NOT"): agregar_texto("NOT ")

    with c3:
        st.write("**Otros**")
        x_cols = st.columns(2)
        if x_cols[0].button("("): agregar_texto("(")
        if x_cols[1].button(")"): agregar_texto(")")
        if st.button("🗑️ Limpiar", use_container_width=True):
            st.session_state.expr = ""
            st.rerun()

    entrada = st.text_input("Expresión actual:", value=st.session_state.expr)
    st.session_state.expr = entrada

    if st.button("🚀 Generar Tabla", type="primary", use_container_width=True):
        if not entrada.strip():
            st.warning("Escribe algo primero.")
        else:
            try:
                df = generar_tabla(entrada)
                st.success("Tabla generada correctamente")
                st.dataframe(df, use_container_width=True)
            except Exception as e:
                st.error(str(e))

if __name__ == "__main__":
    main()