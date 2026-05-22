from django.shortcuts import render
from .forms import ProductoForm
from .utils import (
    clasificar_producto_con_pareto,
    obtener_opciones_productos_csv,
    obtener_producto_por_id,
)


def inicio(request):
    return render(request, 'inventario/inicio.html')


def clasificar_producto(request):
    resultado = None

    if request.method == 'POST':
        producto_seleccionado = request.POST.get('producto_csv', '').strip()

        if producto_seleccionado and 'analizar' not in request.POST:
            producto = obtener_producto_por_id(producto_seleccionado)

            form = ProductoForm()
            form.fields['producto_csv'].choices = obtener_opciones_productos_csv()

            if producto:
                form = ProductoForm(initial={
                    'producto_csv': producto['Producto_ID'],
                    'producto_id': producto['Producto_ID'],
                    'costo_unitario': producto['Costo_Unitario'],
                    'demanda_anual': producto['Demanda_Anual'],
                })
                form.fields['producto_csv'].choices = obtener_opciones_productos_csv()

        elif 'analizar' in request.POST:
            form = ProductoForm(request.POST)
            form.fields['producto_csv'].choices = obtener_opciones_productos_csv()

            if form.is_valid():
                producto_id = form.cleaned_data['producto_id']
                costo_unitario = form.cleaned_data['costo_unitario']
                demanda_anual = form.cleaned_data['demanda_anual']

                resultado = clasificar_producto_con_pareto(
                    producto_id,
                    costo_unitario,
                    demanda_anual
                )

        else:
            form = ProductoForm()
            form.fields['producto_csv'].choices = obtener_opciones_productos_csv()

    else:
        form = ProductoForm()
        form.fields['producto_csv'].choices = obtener_opciones_productos_csv()

    return render(request, 'inventario/clasificar.html', {
        'form': form,
        'resultado': resultado
    })