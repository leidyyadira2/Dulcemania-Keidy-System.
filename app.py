import os
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from datetime import datetime
from database import init_db, get_connection

st.set_page_config(page_title="Dulcemanía Keidy", page_icon="🍬", layout="wide")
init_db()

if "carrito" not in st.session_state:
    st.session_state.carrito = []

IMG_HERO = "assets/caramelos_sin_fondo.png"

# ==========================================
# ESTILOS VISUALES (PALETA DULCEMANÍA KEIDY)
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@500;700&display=swap');
    :root {
        --rosa: #FF5D8F; --naranja: #FF9E00; --crema: #FFF1A8;
        --verde: #7AE582; --azul: #4D96FF; --texto: #3A1630; --fondo: #FFFBEA;
    }
    html, body, [class*="css"], .stApp {
        font-family: 'Nunito', sans-serif;
    }
    .stApp {
        background-color: var(--fondo);
        color: var(--texto);
    }
    header[data-testid="stHeader"] { display: none; }
    .block-container {
        padding-top: 1.2rem;
        max-width: 1280px;
    }
    .stButton > button {
        background-color: var(--rosa) !important;
        color: var(--texto) !important;
        font-family: 'Fredoka', sans-serif !important;
        font-weight: 600 !important;
        border-radius: 999px !important;
        border: 2px solid var(--rosa) !important;
        padding: 0.5rem 1.4rem !important;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #ff427c !important;
        border-color: #ff427c !important;
        transform: scale(1.02);
    }
    .dulce-card {
        background-color: #FFFFFF;
        border: 1px solid var(--crema);
        border-radius: 20px;
        padding: 18px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(58, 22, 48, 0.06);
    }
    .chip {
        display: inline-block;
        color: var(--texto);
        padding: 8px 16px;
        border-radius: 999px;
        font-size: 0.88rem;
        font-weight: 700;
        margin-right: 8px;
        margin-bottom: 8px;
    }
    .badge-amarillo { background-color: var(--crema); color: var(--texto); padding: 6px 16px; border-radius: 999px; font-size: 0.85rem; font-weight: 700; display: inline-block; margin-bottom: 10px; }
    .badge-verde { background-color: var(--verde); color: var(--texto); padding: 6px 14px; border-radius: 999px; font-size: 0.82rem; font-weight: 700; display: inline-block; margin-right: 8px; }
    .badge-azul { background-color: var(--azul); color: var(--texto); padding: 6px 14px; border-radius: 999px; font-size: 0.82rem; font-weight: 700; display: inline-block; }
    .hero-titulo {
        font-family: 'Fredoka', sans-serif;
        font-size: clamp(2.6rem, 5vw, 4.2rem);
        font-weight: 700;
        line-height: 1.05;
        color: var(--texto);
        margin-bottom: 1rem;
    }
    .hero-rosa { color: var(--rosa); }
    .hero-texto { font-size: 1.2rem; max-width: 500px; margin-bottom: 1.2rem; }
    .navbar-brand {
        font-family: 'Fredoka', sans-serif;
        font-size: 1.6rem;
        font-weight: 700;
        color: var(--texto);
    }
    .dul-btn {
        display: inline-flex; align-items: center;
        font-family: 'Fredoka', sans-serif; font-weight: 600; font-size: 1.05rem;
        border-radius: 999px; padding: 12px 28px; min-height: 48px;
        background: var(--rosa); color: var(--texto) !important;
        border: 2px solid var(--rosa); text-decoration: none !important; margin-right: 12px;
    }
    .dul-btn.sec { background: transparent; border-color: var(--texto); }
    .vendido { text-align: center; margin-top: -10px; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# BARRA SUPERIOR DE NAVEGACIÓN
# ==========================================
nav_col1, nav_col2, nav_col3 = st.columns([1.2, 3, 1], vertical_alignment="center")

with nav_col1:
    st.markdown('<div class="navbar-brand">[Dulcemanía Keidy]</div>', unsafe_allow_html=True)

with nav_col2:
    seccion = st.radio(
        "Navegación",
        ["Inicio & Pedido", "Catálogo", "Inventario", "Proveedores", "Reportes e IA"],
        horizontal=True,
        label_visibility="collapsed"
    )

with nav_col3:
    rol = st.selectbox("Rol", ["Administrador", "Cajero", "Almacén"], label_visibility="collapsed")

st.markdown("---")

conn = get_connection()

# ==========================================
# 1. INICIO & HACER PEDIDO (HERO + VENTAS)
# ==========================================
if seccion == "Inicio & Pedido":
    hero1, hero2 = st.columns([1, 1.1], vertical_alignment="center", gap="large")

    with hero1:
        st.markdown('<span class="chip" style="background:var(--crema)">Pedidos y entregas en Lima</span>', unsafe_allow_html=True)
        st.markdown('<div class="hero-titulo">Endulza tu día, <span class="hero-rosa">pide en minutos.</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-texto">Elige tus dulces favoritos, confirmamos el stock al instante y te damos tu nota de pedido.</div>', unsafe_allow_html=True)
        st.markdown(
            '<a class="dul-btn" href="#pedido" target="_self">Hacer pedido</a>'
            '<a class="dul-btn sec" href="#pedido" target="_self">Ver catálogo</a>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<div style="margin-top:18px">'
            '<span class="chip" style="background:var(--verde)">En stock hoy</span>'
            '<span class="chip" style="background:var(--crema)">Nota de pedido incluida</span>'
            '<span class="chip" style="background:var(--azul)">Pago al confirmar</span>'
            '</div>',
            unsafe_allow_html=True
        )

    with hero2:
        if os.path.exists(IMG_HERO):
            st.image(IMG_HERO, width="stretch")
            st.markdown('<div class="vendido"><span class="chip" style="background:var(--naranja)">Más vendido</span></div>', unsafe_allow_html=True)
        else:
            st.warning(f"No encuentro la imagen: {IMG_HERO}. Crea la carpeta 'assets' junto a app.py y copia ahí caramelos_sin_fondo.png")

    st.subheader("Arma tu pedido al instante", anchor="pedido")
    df_prod = pd.read_sql_query("SELECT * FROM productos WHERE stock_actual > 0", conn)

    col_p1, col_p2 = st.columns([1.2, 1])

    with col_p1:
        st.dataframe(
            df_prod[["codigo", "nombre", "categoria", "precio_venta", "stock_actual"]],
            width="stretch",
            hide_index=True
        )

        prod_seleccionado = st.selectbox("Selecciona tu dulce favorito:", df_prod["nombre"].tolist())
        fila_prod = df_prod[df_prod["nombre"] == prod_seleccionado].iloc[0]

        cantidad = st.number_input("Cantidad:", min_value=1, max_value=int(fila_prod["stock_actual"]), value=1)

        if st.button("Agregar a mi pedido"):
            subtotal = round(cantidad * fila_prod["precio_venta"], 2)
            st.session_state.carrito.append({
                "id_producto": int(fila_prod["id_producto"]),
                "producto": fila_prod["nombre"],
                "cantidad": int(cantidad),
                "precio": float(fila_prod["precio_venta"]),
                "subtotal": subtotal
            })
            st.success(f"¡Listo! Agregaste {cantidad}x {fila_prod['nombre']}")

    with col_p2:
        st.subheader("Nota de Pedido Actual", anchor="nota")
        if st.session_state.carrito:
            df_carrito = pd.DataFrame(st.session_state.carrito)
            st.dataframe(df_carrito[["producto", "cantidad", "precio", "subtotal"]], width="stretch", hide_index=True)

            total_pagar = round(df_carrito["subtotal"].sum(), 2)
            st.metric("Total a Pagar", f"S/ {total_pagar:.2f}")

            cliente = st.text_input("Nombre del Cliente:", value="Cliente Lima")
            metodo_pago = st.radio("Método de Pago:", ["Efectivo", "Yape", "Plin", "Tarjeta"], horizontal=True)

            if metodo_pago == "Efectivo":
                monto_recibido = st.number_input("Monto recibido (S/):", min_value=total_pagar, value=total_pagar)
                vuelto = round(monto_recibido - total_pagar, 2)
                st.info(f"Vuelto a entregar: S/ {vuelto:.2f}")

            b1, b2 = st.columns(2)
            with b1:
                if st.button("Confirmar y Cobrar"):
                    cursor = conn.cursor()
                    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    cursor.execute(
                        "INSERT INTO ventas (fecha, cliente, metodo_pago, total, estado) VALUES (?, ?, ?, ?, ?)",
                        (fecha_actual, cliente, metodo_pago, total_pagar, "PAGADO")
                    )
                    id_venta = cursor.lastrowid

                    for item in st.session_state.carrito:
                        cursor.execute(
                            "INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal) VALUES (?, ?, ?, ?, ?)",
                            (id_venta, item["id_producto"], item["cantidad"], item["precio"], item["subtotal"])
                        )
                        cursor.execute(
                            "UPDATE productos SET stock_actual = stock_actual - ? WHERE id_producto = ?",
                            (item["cantidad"], item["id_producto"])
                        )
                    conn.commit()
                    st.session_state.carrito = []
                    st.success("¡Pedido confirmado y stock actualizado!")
                    st.rerun()
            with b2:
                if st.button("Vaciar Pedido"):
                    st.session_state.carrito = []
                    st.rerun()
        else:
            st.info("Tu nota de pedido está vacía. Elige tus dulces a la izquierda.")

# ==========================================
# 2. CATÁLOGO VISUAL DE DULCES
# ==========================================
elif seccion == "Catálogo":
    st.header("Catálogo de Dulces Disponibles")
    df_cat = pd.read_sql_query("SELECT * FROM productos", conn)

    cols = st.columns(3)
    for idx, row in df_cat.iterrows():
        with cols[idx % 3]:
            estado_badge = (
                f'<span class="badge-verde">En stock: {row["stock_actual"]} unid.</span>'
                if row["stock_actual"] > row["stock_minimo"]
                else f'<span class="badge-amarillo">Últimas {row["stock_actual"]} unid.</span>'
            )
            st.markdown(f"""
                <div class="dulce-card">
                    <div style="font-size:0.8rem; color:#6B7280; font-weight:700;">{row['codigo']} • {row['categoria']}</div>
                    <h4 style="margin: 6px 0; color:#3A1630;">{row['nombre']}</h4>
                    <div style="font-size:1.4rem; font-weight:900; color:#FF5D8F; margin-bottom:10px;">
                        S/ {row['precio_venta']:.2f}
                    </div>
                    {estado_badge}
                </div>
            """, unsafe_allow_html=True)

# ==========================================
# 3. GESTIÓN DE INVENTARIO
# ==========================================