from django import forms
from .models import Message


class AskForm(forms.ModelForm):
    """
    Form for sending an anonymous message.
    Only the body is editable — recipient is set in the view.
    """

    class Meta:
        model = Message
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "maxlength": 500,
                "placeholder": "Type something kind, curious, or fun…",
            }),
        }

    def clean_body(self):
        body = self.cleaned_data.get("body", "").strip()
        if len(body) < 2:
            raise forms.ValidationError("Message is too short.")
        return body