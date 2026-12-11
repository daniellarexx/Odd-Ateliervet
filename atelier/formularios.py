"""
Núcleo compartido de formularios (módulo atelier).

FormularioOdd aplica a todos los módulos las mismas convenciones de la
interfaz Odd Atelier: campos obligatorios (RN-01), estilo .form-control
y mensajes de error en español. Cada módulo hereda de aquí y solo agrega
sus propias reglas, sin repetir código (alta cohesión).
"""

from django import forms

_MENSAJE_REQUERIDO_POR_DEFECTO = str(forms.Field.default_error_messages["required"])


class FormularioOdd(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.required = True
            clases = campo.widget.attrs.get("class", "")
            if "form-control" not in clases:
                campo.widget.attrs["class"] = f"{clases} form-control".strip()
            # Respeta los mensajes que el módulo ya definió en Meta.error_messages.
            if str(campo.error_messages.get("required")) == _MENSAJE_REQUERIDO_POR_DEFECTO:
                etiqueta = str(campo.label or "este campo").lower()
                campo.error_messages["required"] = f"El campo {etiqueta} es obligatorio."
