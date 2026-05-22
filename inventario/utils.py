import csv
import os


def asignar_clase_abc(porcentaje_acumulado):
    if porcentaje_acumulado <= 0.80:
        return 'A'
    elif porcentaje_acumulado <= 0.95:
        return 'B'
    else:
        return 'C'


def limpiar_precio(valor):
    if valor is None:
        return 0.0

    valor = str(valor).strip()
    valor = valor.replace('$', '').replace(',', '').strip()

    if valor == '':
        return 0.0

    try:
        return float(valor)
    except ValueError:
        return 0.0


def limpiar_demanda(valor):
    if valor is None:
        return 0.0

    valor = str(valor).strip()

    if valor == '':
        return 0.0

    try:
        return float(valor)
    except ValueError:
        return 0.0


def obtener_ruta_csv():
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sales.csv')


def construir_inventario_base_desde_csv():
    ruta_csv = obtener_ruta_csv()
    inventario = []

    with open(ruta_csv, mode='r', encoding='utf-8', newline='') as archivo:
        lector = csv.DictReader(archivo)

        for fila in lector:
            nombre = str(fila.get('Product', '')).strip()
            producto_id = str(abs(hash(nombre)))[:8]
            costo_unitario = limpiar_precio(fila.get('Cost_Price'))
            demanda_anual = limpiar_demanda(fila.get('Price'))

            if producto_id and nombre and costo_unitario > 0 and demanda_anual > 0:
                inventario.append({
                    'Producto_ID': producto_id,
                    'Nombre': nombre,
                    'Costo_Unitario': costo_unitario,
                    'Demanda_Anual': demanda_anual
                })

    return inventario


def obtener_opciones_productos_csv(limite=200):
    inventario = construir_inventario_base_desde_csv()
    opciones = [('', '--- Selecciona un producto ---')]

    for item in inventario[:limite]:
        texto = f"{item['Producto_ID']} - {item['Nombre'][:60]}"
        opciones.append((item['Producto_ID'], texto))

    return opciones


def obtener_producto_por_id(producto_id):
    inventario = construir_inventario_base_desde_csv()

    for item in inventario:
        if item['Producto_ID'] == str(producto_id):
            return item

    return None


def clasificar_producto_con_pareto(producto_id, costo_unitario, demanda_anual):
    inventario = construir_inventario_base_desde_csv()

    nuevo_producto = {
        'Producto_ID': producto_id,
        'Nombre': 'Producto ingresado por usuario',
        'Costo_Unitario': costo_unitario,
        'Demanda_Anual': demanda_anual,
    }

    inventario.append(nuevo_producto)

    for item in inventario:
        item['Valor_Consumo'] = item['Costo_Unitario'] * item['Demanda_Anual']

    inventario.sort(key=lambda x: x['Valor_Consumo'], reverse=True)

    total_valor = sum(item['Valor_Consumo'] for item in inventario)

    if total_valor == 0:
        return None

    acumulado = 0
    for item in inventario:
        acumulado += item['Valor_Consumo']
        item['Porcentaje_Acumulado'] = acumulado / total_valor
        item['Porcentaje_Acumulado_100'] = round(item['Porcentaje_Acumulado'] * 100, 2)
        item['Clase_ABC'] = asignar_clase_abc(item['Porcentaje_Acumulado'])

    fila_producto = None
    posicion = None

    for i, item in enumerate(inventario, start=1):
        if item['Producto_ID'] == producto_id:
            fila_producto = item
            posicion = i
            break

    if fila_producto is None:
        return None

    if fila_producto['Clase_ABC'] == 'A':
        recomendacion = 'Control estricto, conteo frecuente y maxima prioridad.'
    elif fila_producto['Clase_ABC'] == 'B':
        recomendacion = 'Control intermedio, revision periodica.'
    else:
        recomendacion = 'Control basico, seguimiento simple y menor prioridad.'

    top_10 = inventario[:10]

    conteo_a = sum(1 for item in top_10 if item['Clase_ABC'] == 'A')
    conteo_b = sum(1 for item in top_10 if item['Clase_ABC'] == 'B')
    conteo_c = sum(1 for item in top_10 if item['Clase_ABC'] == 'C')

    pareto_labels = [item['Producto_ID'] for item in top_10]
    pareto_valores = [round(item['Valor_Consumo'], 2) for item in top_10]
    pareto_acumulados = [item['Porcentaje_Acumulado_100'] for item in top_10]

    return {
        'producto_id': fila_producto['Producto_ID'],
        'nombre': fila_producto.get('Nombre', ''),
        'costo_unitario': fila_producto['Costo_Unitario'],
        'demanda_anual': fila_producto['Demanda_Anual'],
        'valor_consumo': round(fila_producto['Valor_Consumo'], 2),
        'porcentaje_acumulado': fila_producto['Porcentaje_Acumulado_100'],
        'clase_abc': fila_producto['Clase_ABC'],
        'recomendacion': recomendacion,
        'top_10': top_10,
        'posicion': posicion,
        'conteo_a': conteo_a,
        'conteo_b': conteo_b,
        'conteo_c': conteo_c,
        'cantidad_registros_csv': len(inventario),
        'pareto_labels_json': pareto_labels,
        'pareto_valores_json': pareto_valores,
        'pareto_acumulados_json': pareto_acumulados,
    }