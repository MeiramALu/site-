from django import forms

from .models import Lead


class LeadForm(forms.ModelForm):
    # Поле-ловушка: человек его не видит, а спам-боты заполняют
    website = forms.CharField(required=False)

    @property
    def is_spam(self):
        return bool(self.data.get('website'))


class QuestionForm(LeadForm):
    class Meta:
        model = Lead
        fields = ['name', 'contact', 'comment']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['comment'].required = True


class QuoteForm(LeadForm):
    class Meta:
        model = Lead
        fields = ['model', 'qty', 'comment', 'name', 'contact', 'company']
