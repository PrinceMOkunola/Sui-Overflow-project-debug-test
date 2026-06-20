# urls.py
from django.contrib import admin #  Fixed: changed 'From' to lowercase 'from'
from django.urls import path
from nft_api.views import (
    upload_to_walrus, 
    sync_equip_accessory, 
    sync_remove_accessory,
    get_rendered_character
)

urlpatterns = [
    # Django Admin Panel
    path('admin/', admin.site.urls),
    
    # 1. Asset Upload & Minting Route (Walrus + Sui Testnet)
    path('api/upload/', upload_to_walrus, name='walrus_upload'),
    
    # 2. Composable "Swallow" Mechanics (Equip / Unequip Accessories)
    path('api/sync/equip/', sync_equip_accessory, name='sync_equip_accessory'),
    path('api/sync/unequip/', sync_remove_accessory, name='sync_remove_accessory'),
    
    # 3. Dynamic Image Compositing Renderer Engine
    path('api/character/render/<str:character_id>/', get_rendered_character, name='render_character'),
]
