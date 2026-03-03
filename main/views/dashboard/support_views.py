from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def support(request):
    """Page de support avec liste des tickets et création"""
    # Pour l'instant, on affiche juste la page sans logique de tickets
    context = {
        "tickets": [],  # Liste vide pour l'instant
        "open_tickets": 0,
        "resolved_tickets": 0,
    }
    
    return render(request, "private_area/support.html", context)

@login_required
def support_ticket(request):
    """Page de support avec liste des tickets et création"""
    return render(request, "private_area/support.html")

def ticket_detail(request, ticket_id):
    """Détail d'un ticket avec réponses"""
    # Pour l'instant, rediriger vers la page support
    messages.error(request, "Ticket non trouvé.")
    return redirect("support") 