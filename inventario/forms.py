from django import forms


class ProductoForm(forms.Form):
    producto_csv = forms.ChoiceField(
        label='Selecciona un producto real del CSV',
        choices=[],
        required=False
    )
    producto_id = forms.CharField(label='ID del producto', max_length=50)
    costo_unitario = forms.FloatField(label='Costo unitario')
    demanda_anual = forms.FloatField(label='Demanda estimada')