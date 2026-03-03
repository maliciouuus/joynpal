"""
✅ MIGRÉ vers UnicornReview
Les reviews sont maintenant gérées via UnicornReview
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from ..models.unicorn.reviews import UnicornReview

class EscortReviewForm(forms.ModelForm):
    """
    ✅ Formulaire pour les avis sur les escorts - Utilise UnicornReview
    """
    class Meta:
        model = UnicornReview
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(
                attrs={
                    'class': 'form-control unicorn-select',
                    'data-validation': 'required'
                },
                choices=[
                    (1, '★☆☆☆☆'),
                    (2, '★★☆☆☆'),
                    (3, '★★★☆☆'),
                    (4, '★★★★☆'),
                    (5, '★★★★★')
                ]
            ),
            'comment': forms.Textarea(
                attrs={
                    'class': 'form-control unicorn-textarea',
                    'rows': 4,
                    'placeholder': _("Partagez votre expérience..."),
                    'data-validation': 'required|min:10'
                }
            )
        }

    def clean_comment(self):
        comment = self.cleaned_data.get('comment')
        if len(comment) < 10:
            raise forms.ValidationError(
                _("Votre commentaire doit faire au moins 10 caractères.")
            )
        return comment

    def __init__(self, *args, **kwargs):
        self.reviewer = kwargs.pop('reviewer', None)
        self.escort = kwargs.pop('escort', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        review = super().save(commit=False)
        if self.reviewer:
            review.reviewer = self.reviewer
        if self.escort:
            review.escort = self.escort
        if commit:
            review.save()
        return review
