from django import forms
from .models import SchemeOfWork


class SchemeOfWorkForm(forms.ModelForm):
    class Meta:
        model = SchemeOfWork
        fields = [
            'subject', 'grade', 'term', 'week', 'topic', 'subtopic',
            'objectives', 'activities', 'resources', 'evaluation'
        ]
        widgets = {
            'objectives': forms.Textarea(attrs={'rows': 3}),
            'activities': forms.Textarea(attrs={'rows': 3}),
            'resources': forms.Textarea(attrs={'rows': 2}),
            'evaluation': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            # Preserve any existing classes
            existing = field.widget.attrs.get('class', '')
            if isinstance(field.widget, forms.Select):
                base = 'form-select'
            elif isinstance(field.widget, forms.CheckboxInput):
                base = 'form-check-input'
            else:
                base = 'form-control'
            field.widget.attrs['class'] = (existing + ' ' + base).strip()

    def clean_week(self):
        week = self.cleaned_data.get('week')
        if week is None:
            return week
        if week < 1 or week > 53:
            raise forms.ValidationError('Week must be between 1 and 53.')
        return week

    def clean(self):
        cleaned = super().clean()
        # Normalize whitespace for string fields
        for field in ['subject', 'grade', 'term', 'topic', 'subtopic']:
            val = cleaned.get(field)
            if isinstance(val, str):
                cleaned[field] = val.strip()
        return cleaned


class ImportCSVForm(forms.Form):
    file = forms.FileField(widget=forms.ClearableFileInput(attrs={'class': 'form-control'}))
