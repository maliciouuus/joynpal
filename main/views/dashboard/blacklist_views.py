from django.shortcuts import render
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from main.models import BlacklistedClient
from main.forms import BlacklistForm

@login_required
def client_blacklist(request):
    """Page de gestion de la blacklist des clients"""

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add':
            form = BlacklistForm(request.POST)
            print(f"DEBUG - Form data: {request.POST}")
            print(f"DEBUG - Form is valid: {form.is_valid()}")
            if not form.is_valid():
                print(f"DEBUG - Form errors: {form.errors}")
                for field, errors in form.errors.items():
                    print(f"DEBUG - Field '{field}' errors: {errors}")
            
            if form.is_valid():
                try:
                    # Ajouter un numéro à la blacklist
                    phone_number = form.cleaned_data['phone_number']
                    message = form.cleaned_data['message']
                    
                    print(f"DEBUG - Données reçues: phone={phone_number}, message={message}")
                    
                    # Créer l'entrée blacklist directement
                    BlacklistedClient.objects.create(
                        phone_number=phone_number,
                        message=message,
                        added_by=request.user
                    )
                    return JsonResponse({'success': True, 'message': 'Number added to blacklist'})
                    
                except Exception as e:
                    print(f"DEBUG - Error during addition: {str(e)}")
                    return JsonResponse({
                        'success': False,
                        'message': f'Erreur lors de l\'ajout: {str(e)}'
                    })
            else:
                # Si le formulaire n'est pas valide, retourner les erreurs
                errors = {field: error[0] for field, error in form.errors.items()}
                return JsonResponse({
                    'success': False,
                    'message': 'Invalid form',
                    'errors': errors
                })
        
        elif action == 'search':
            try:
                phone_number = request.POST.get('phone_number')
                if not phone_number:
                    return JsonResponse({
                        'success': False,
                        'message': 'Phone number required'
                    })

                # Nettoyer le numéro de téléphone pour la recherche
                search_number = phone_number.strip().replace(' ', '')
                if search_number.startswith('+'):
                    # Si le numéro commence par +, chercher aussi sans le +
                    search_without_plus = search_number[1:]
                else:
                    # Si le numéro ne commence pas par +, chercher aussi avec le +
                    search_without_plus = search_number
                    search_number = '+' + search_number

                # Récupérer tous les numéros et les filtrer après avoir retiré les espaces
                all_blacklisted = BlacklistedClient.objects.all()
                results = [
                    client for client in all_blacklisted
                    if search_number in client.phone_number.replace(' ', '') or
                    search_without_plus in client.phone_number.replace(' ', '')
                ]

                print(f"DEBUG - Recherche pour: {search_number} ou {search_without_plus}")
                print(f"DEBUG - Résultats trouvés: {len(results)}")

                # Formater les résultats
                results_data = [{
                    'phone': result.phone_number,
                    'message': result.message,
                    'date': result.created_at.strftime('%b %d, %Y %H:%M'),
                    'added_by': result.added_by.username if result.added_by else 'Unknown'
                } for result in results]

                return JsonResponse({
                    'success': True,
                    'results': results_data
                })

            except Exception as e:
                print(f"DEBUG - Error during search: {str(e)}")
                return JsonResponse({
                    'success': False,
                    'message': f'Error during search: {str(e)}'
                })
        
        elif action == 'delete':
            try:
                phone_number = request.POST.get('phone_number')
                if phone_number:
                    BlacklistedClient.objects.filter(phone_number=phone_number).delete()
                    return JsonResponse({'success': True})
                return JsonResponse({'success': False, 'message': 'Number not provided'})
            except Exception as e:
                return JsonResponse({'success': False, 'message': str(e)})
    
    # GET request - afficher la page avec les clients dangereux
    form = BlacklistForm()
    
    # Récupérer les entrées de la blacklist, triées par date (plus récentes en premier)
    blacklisted_clients = BlacklistedClient.objects.all().order_by('-created_at')
    
    # Pagination
    paginator = Paginator(blacklisted_clients, 20)  # 20 entrées par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'blacklisted_clients': page_obj,
    }
    
    return render(request, 'private_area/client_blacklist.html', context)