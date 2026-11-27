import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from datetime import datetime
from database import init_db, get_connection

st.set_page_config(page_title="Dulcemanía Keidy", page_icon="🍬", layout="wide")
init_db()

# Inicializar carrito de compras en sesión
if "carrito" not in st.session_state:
    st.session_state.carrito = []

# Barra lateral (Menú Principal y Roles según RUP)
st.sidebar.title("🍬 Dulcemanía Keidy")
rol = st.sidebar.selectbox("Rol de Usuario", ["Administrador", "Cajero/Vendedor", "Asistente de Almacén"])
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Menú Principal",
    [
        "🛒 Realizar y Cobrar Venta",
        "📦 Gestión de Inventario",
        "🚚 Pedidos a Proveedor",
        "📊 Reportes y Ganancias",
        "🤖 Predicción de Ventas (IA)"
    ]
)

conn = get_connection()

# ==========================================
# 1. MÓDULO DE VENTAS (CUN01 y CUN02)
# ==========================================
if menu == "🛒 Realizar y Cobrar Venta":
    st.header("🛒 Sistema de Ventas — Realizar y Cobrar Pedido")
    
    df_prod = pd.read_sql_query("SELECT * FROM productos WHERE stock_actual > 0", conn)
    
    col1, col2 = st.columns([1.2, 1])
    
    with col1:
        st.subheader("Catálogo Disponible")
        st.dataframe(
            df_prod[["codigo", "nombre", "categoria", "precio_venta", "stock_actual"]],
            width="stretch",
            hide_index=True
        )
        
        st.markdown("#### Agregar producto al pedido")
        prod_seleccionado = st.selectbox("Selecciona dulce:", df_prod["nombre"].tolist())
        fila_prod = df_prod[df_prod["nombre"] == prod_seleccionado].iloc[0]
        
        cantidad = st.number_input("Cantidad:", min_value=1, max_value=int(fila_prod["stock_actual"]), value=1)
        
        if st.button("➕ Agregar al pedido"):
            subtotal = round(cantidad * fila_prod["precio_venta"], 2)
            st.session_state.carrito.append({
                "id_producto": int(fila_prod["id_producto"]),
                "producto": fila_prod["nombre"],
                "cantidad": int(cantidad),
                "precio": float(fila_prod["precio_venta"]),
                "subtotal": subtotal
            })
            st.success(f"Agregado: {cantidad}x {fila_prod['nombre']}")

    with col2:
        st.subheader("Detalle del Pedido Actual")
        if st.session_state.carrito:
            df_carrito = pd.DataFrame(st.session_state.carrito)
            st.dataframe(df_carrito[["producto", "cantidad", "precio", "subtotal"]], width="stretch", hide_index=True)
            
            total_pagar = round(df_carrito["subtotal"].sum(), 2)
            st.metric("Total a Pagar", f"S/ {total_pagar:.2f}")
            
            cliente = st.text_input("Nombre del Cliente:", value="Cliente Mostrador")
            metodo_pago = st.radio("Método de Pago:", ["Efectivo", "Yape", "Plin", "Tarjeta"], horizontal=True)
            
            if metodo_pago == "Efectivo":
                monto_recibido = st.number_input("Monto recibido (S/):", min_value=total_pagar, value=total_pagar)
                vuelto = round(monto_recibido - total_pagar, 2)
                st.info(f"Vuelto a entregar: S/ {vuelto:.2f}")
            
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ Cobrar Venta", type="primary"):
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
                    st.success("¡Venta registrada y stock actualizado!")
                    st.rerun()
            with c2:
                if st.button("🗑️ Cancelar Pedido"):
                    st.session_state.carrito = []
                    st.rerun()
        else:
            st.info("El carrito está vacío. Selecciona productos de la izquierda.")

# ==========================================
# 2. MÓDULO DE INVENTARIO (CUN01 - CUN04)
# ==========================================
elif menu == "📦 Gestión de Inventario":
    st.header("📦 Control de Inventario y Alertas de Stock")
    
    df_inv = pd.read_sql_query("""
        SELECT p.id_producto, p.codigo, p.nombre, p.categoria, p.precio_compra, p.precio_venta, 
               p.stock_actual, p.stock_minimo, pr.nombre AS proveedor
        FROM productos p
        LEFT JOIN proveedores pr ON p.id_proveedor = pr.id_proveedor
    """, conn)
    
    # Alertas de stock bajo (RF-005 / RF-PP02)
    bajo_stock = df_inv[df_inv["stock_actual"] <= df_inv["stock_minimo"]]
    if not bajo_stock.empty:
        st.error(f"⚠️ ¡Alerta! Tienes {len(bajo_stock)} producto(s) por debajo del stock mínimo: {', '.join(bajo_stock['nombre'].tolist())}")
    
    st.dataframe(df_inv.drop(columns=["id_producto"]), width="stretch", hide_index=True)
    
    st.markdown("---")
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.subheader("➕ Registrar Nuevo Producto")
        with st.form("form_nuevo_prod"):
            cod = st.text_input("Código (ej. DUL-006):")
            nom = st.text_input("Nombre del dulce:")
            cat = st.selectbox("Categoría:", ["Caramelos", "Chocolates", "Galletas", "Gomitas", "Snacks"])
            p_compra = st.number_input("Precio Compra (S/):", min_value=0.1, step=0.1)
            p_venta = st.number_input("Precio Venta (S/):", min_value=0.1, step=0.1)
            s_ini = st.number_input("Stock Inicial:", min_value=1, step=1)
            s_min = st.number_input("Stock Mínimo:", min_value=1, value=10)
            
            if st.form_submit_button("Guardar Producto"):
                try:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO productos (codigo, nombre, categoria, precio_compra, precio_venta, stock_actual, stock_minimo, id_proveedor)
                        VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                    """, (cod, nom, cat, p_compra, p_venta, s_ini, s_min))
                    conn.commit()
                    st.success("Producto registrado correctamente.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error (verifica que el código no esté duplicado): {e}")

    with col_b:
        st.subheader("🔄 Ajuste Manual de Inventario (Conteo Físico)")
        prod_ajustar = st.selectbox("Producto a actualizar:", df_inv["nombre"].tolist())
        nuevo_stock = st.number_input("Nuevo stock real:", min_value=0, step=1)
        if st.button("Actualizar Stock"):
            cursor = conn.cursor()
            cursor.execute("UPDATE productos SET stock_actual = ? WHERE nombre = ?", (nuevo_stock, prod_ajustar))
            conn.commit()
            st.success("Stock actualizado.")
            st.rerun()

# ==========================================
# 3. PEDIDOS A PROVEEDOR (CUN06)
# ==========================================
elif menu == "🚚 Pedidos a Proveedor":
    st.header("🚚 Reposición y Pedidos a Proveedores")
    
    df_prod = pd.read_sql_query("SELECT * FROM productos", conn)
    df_prov = pd.read_sql_query("SELECT * FROM proveedores", conn)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Generar Orden de Compra")
        prov_sel = st.selectbox("Proveedor:", df_prov["nombre"].tolist())
        prod_sel = st.selectbox("Producto a reponer:", df_prod["nombre"].tolist())
        cant_pedir = st.number_input("Cantidad a solicitar:", min_value=5, value=20)
        
        if st.button("Generar y Recibir Pedido"):
            id_prov = int(df_prov[df_prov["nombre"] == prov_sel].iloc[0]["id_proveedor"])
            id_prod = int(df_prod[df_prod["nombre"] == prod_sel].iloc[0]["id_producto"])
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO pedidos_proveedor (fecha, id_proveedor, id_producto, cantidad, estado) VALUES (?, ?, ?, ?, ?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M"), id_prov, id_prod, cant_pedir, "RECIBIDO")
            )
            cursor.execute("UPDATE productos SET stock_actual = stock_actual + ? WHERE id_producto = ?", (cant_pedir, id_prod))
            conn.commit()
            st.success(f"Orden registrada y +{cant_pedir} unidades sumadas al inventario.")
            st.rerun()

    with col2:
        st.subheader("Historial de Pedidos a Proveedores")
        df_hist = pd.read_sql_query("""
            SELECT pp.fecha, pr.nombre AS proveedor, p.nombre AS producto, pp.cantidad, pp.estado
            FROM pedidos_proveedor pp
            JOIN proveedores pr ON pp.id_proveedor = pr.id_proveedor
            JOIN productos p ON pp.id_producto = p.id_producto
            ORDER BY pp.id_pedido_prov DESC
        """, conn)
        st.dataframe(df_hist, width="stretch", hide_index=True)

# ==========================================
# 4. REPORTES Y GANANCIAS (CUN05)
