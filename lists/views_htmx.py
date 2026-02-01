from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.core.exceptions import PermissionDenied
from .models import BagList, BagListSection, BagListItem


# ========================================
# UTILIDADES DE VALIDACIÓN
# ========================================

def validate_ownership(user, obj):
    """
    Valida que el usuario sea propietario del objeto.
    Lanza PermissionDenied si no lo es.
    """
    if hasattr(obj, 'owner'):
        if obj.owner != user.profile:
            raise PermissionDenied("No tienes permiso para realizar esta acción.")
    elif hasattr(obj, 'baglist'):
        if obj.baglist.owner != user.profile:
            raise PermissionDenied("No tienes permiso para realizar esta acción.")
    else:
        raise PermissionDenied("No tienes permiso para realizar esta acción.")


# ========================================
# EDITOR PRINCIPAL
# ========================================

@login_required
def htmx_editor(request):
    """Vista principal del editor HTMX de BagLists."""
    baglists = BagList.objects.filter(
        owner=request.user.profile, 
        is_deleted=False
    ).order_by("-updated_at")
    
    return render(request, "lists/baglist_edit_htmx.html", {
        "baglists": baglists
    })


# ========================================
# SECCIONES (subBagLists)
# ========================================

@login_required
def htmx_baglist_sections(request):
    """Carga todas las secciones de una BagList seleccionada (HTMX)."""
    baglist_id = request.GET.get("baglist_id")
    
    if not baglist_id:
        return JsonResponse({
            "success": False, 
            "error": "ID de BagList no proporcionado"
        }, status=400)
    
    baglist = get_object_or_404(BagList, id=baglist_id)
    
    # Validar ownership
    validate_ownership(request.user, baglist)
    
    return render(request, "partials/baglist_sections_list.html", {
        "baglist": baglist
    })


# ========================================
# ITEM PICKER
# ========================================

@login_required
def htmx_item_picker(request):
    """Muestra un listado rápido de items del usuario para asociar a una subBagList."""
    section_id = request.GET.get("section_id")
    profile = request.user.profile

    section = (
        BagListSection.objects
        .filter(id=section_id)
        .select_related("baglist", "baglist__owner")
        .first()
    )
    
    if not section:
        return JsonResponse({
            "success": False, 
            "error": "Sección no encontrada"
        }, status=404)
    
    # Validar ownership
    validate_ownership(request.user, section)

    # IDs de items ya asociados a ESTA SECCIÓN
    existing_item_ids = set(section.items.values_list("id", flat=True))

    # Últimos 90 items del usuario (de cualquier baglist suya)
    user_items = (
        BagListItem.objects
        .filter(baglist__owner=profile)
        .select_related("snapshot")
        .order_by("-created_at")[:90]
    )

    return render(request, "partials/item_picker_modal.html", {
        "user_items": user_items,
        "active_section_id": section_id,
        "existing_item_ids": existing_item_ids,
    })


@login_required
def htmx_add_item_to_section(request):
    """Asocia un item existente a una sección concreta y lo devuelve renderizado."""
    if request.method != "POST":
        return JsonResponse({
            "success": False, 
            "error": "Método inválido"
        }, status=400)

    section_id = request.POST.get("section_id")
    item_id = request.POST.get("item_id")

    # Obtener item
    item = (
        BagListItem.objects
        .filter(id=item_id)
        .select_related("snapshot", "baglist", "baglist__owner")
        .first()
    )
    
    # Obtener sección
    section = (
        BagListSection.objects
        .filter(id=section_id)
        .select_related("baglist", "baglist__owner")
        .first()
    )

    if not item or not section:
        return JsonResponse({
            "success": False, 
            "error": "Item o sección no encontrados"
        }, status=404)

    # Validar ownership de ambos
    validate_ownership(request.user, item)
    validate_ownership(request.user, section)
    
    # Validar que el item pertenece a una BagList del mismo usuario que la sección
    if item.baglist.owner != section.baglist.owner:
        return JsonResponse({
            "success": False, 
            "error": "No puedes asociar items de otros usuarios"
        }, status=403)

    # Asociar el item
    item.section = section
    item.save(update_fields=["section", "updated_at"])

    # Renderizar el nuevo HTML del item
    return render(request, "partials/item_row.html", {
        "item": item, 
        "section": section
    })


# ========================================
# ACTUALIZAR TÍTULO DE SECCIÓN
# ========================================

@login_required
def htmx_update_section_title(request):
    """Actualiza el título de una subBagList (sección) vía HTMX."""
    if request.method != "POST":
        return JsonResponse({
            "success": False, 
            "error": "Método inválido"
        }, status=400)
    
    section_id = request.POST.get("section_id")
    title = request.POST.get("title", "").strip()

    if not title:
        return JsonResponse({
            "success": False, 
            "error": "El título no puede estar vacío"
        }, status=400)

    section = (
        BagListSection.objects
        .filter(id=section_id)
        .select_related("baglist", "baglist__owner")
        .first()
    )
    
    if not section:
        return JsonResponse({
            "success": False, 
            "error": "Sección no encontrada"
        }, status=404)

    # Validar ownership
    validate_ownership(request.user, section)

    section.title = title
    section.save(update_fields=["title", "updated_at"])
    
    return JsonResponse({
        "success": True, 
        "title": title
    })


# ========================================
# ELIMINAR SECCIÓN
# ========================================

@login_required
def htmx_delete_section(request):
    """Elimina una sección (solo la sección, no los items)."""
    if request.method != "POST":
        return JsonResponse({
            "success": False, 
            "error": "Método no permitido"
        }, status=400)
    
    section_id = request.POST.get("section_id")
    
    section = (
        BagListSection.objects
        .filter(id=section_id)
        .select_related("baglist", "baglist__owner")
        .first()
    )
    
    if not section:
        return JsonResponse({
            "success": False, 
            "error": "Sección no encontrada"
        }, status=404)
    
    # Validar ownership
    validate_ownership(request.user, section)
    
    section.delete()
    
    return JsonResponse({"success": True})


# ========================================
# ACTUALIZAR DESCRIPCIÓN
# ========================================

@login_required
def htmx_update_section_description(request):
    """Actualiza la descripción de una subBagList."""
    if request.method != "POST":
        return JsonResponse({
            "success": False, 
            "error": "Método no permitido"
        }, status=400)
    
    section_id = request.POST.get("section_id")
    desc = request.POST.get("description", "")
    
    section = (
        BagListSection.objects
        .filter(id=section_id)
        .select_related("baglist", "baglist__owner")
        .first()
    )
    
    if not section:
        return JsonResponse({
            "success": False, 
            "error": "Sección no encontrada"
        }, status=404)
    
    # Validar ownership
    validate_ownership(request.user, section)
    
    section.description = desc
    section.save(update_fields=["description", "updated_at"])
    
    return JsonResponse({"success": True})


# ========================================
# ACTUALIZAR POSICIÓN
# ========================================

@login_required
def htmx_update_section_position(request):
    """Actualiza la posición de una sección."""
    if request.method != "POST":
        return JsonResponse({
            "success": False, 
            "error": "Método no permitido"
        }, status=400)
    
    section_id = request.POST.get("section_id")
    pos = request.POST.get("position")
    
    try:
        pos = int(pos)
    except (ValueError, TypeError):
        return JsonResponse({
            "success": False, 
            "error": "Posición inválida"
        }, status=400)
    
    section = (
        BagListSection.objects
        .filter(id=section_id)
        .select_related("baglist", "baglist__owner")
        .first()
    )
    
    if not section:
        return JsonResponse({
            "success": False, 
            "error": "Sección no encontrada"
        }, status=404)
    
    # Validar ownership
    validate_ownership(request.user, section)
    
    section.position = pos
    section.save(update_fields=["position", "updated_at"])
    
    return JsonResponse({"success": True})


# ========================================
# DESASOCIAR ITEM DE UNA SECCIÓN
# ========================================

@login_required
def htmx_remove_item_from_section(request):
    """Desasocia un item de su sección (no lo elimina del usuario)."""
    if request.method != "POST":
        return JsonResponse({
            "success": False, 
            "error": "Método inválido"
        }, status=400)

    section_id = request.POST.get("section_id")
    item_id = request.POST.get("item_id")

    item = (
        BagListItem.objects
        .filter(id=item_id, section_id=section_id)
        .select_related("baglist", "baglist__owner")
        .first()
    )

    if not item:
        return JsonResponse({
            "success": False, 
            "error": "Item no encontrado en esta sección"
        }, status=404)

    # Validar ownership
    validate_ownership(request.user, item)

    # Desasociar (mantener el item en la BagList pero sin sección)
    item.section = None
    item.save(update_fields=["section", "updated_at"])

    return JsonResponse({"success": True})
