import io
import requests
import subprocess
import json
from django.http import HttpResponse
from rest_framework.decorators import api_view
from PIL import Image

import subprocess
import requests
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import CharacterNFT, EquippableNFT

# The public Walrus Testnet publisher endpoint
WALRUS_PUBLISHER_URL = "https://publisher.walrus-testnet.walrus.space"
WALRUS_AGGREGATOR_URL = "https://aggregator.walrus-testnet.walrus.space"

@csrf_exempt
@api_view(['GET', 'POST'])
def upload_to_walrus(request):
    if request.method == 'GET':
        return render(request, 'nft_api/upload.html')

    # 1. Extract form text data
    asset_name = request.data.get('name')
    description = request.data.get('description')
    asset_type = request.data.get('asset_type')
    recipient_wallet = request.data.get('recipient_address')
    uploaded_file = request.FILES.get('image')

    if not uploaded_file:
        return Response({"error": "No image file provided in the 'image' field."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        file_bytes = uploaded_file.read()

        # Stream bytes to Walrus Testnet
        walrus_response = requests.put(
            f"{WALRUS_PUBLISHER_URL}/v1/blobs?epochs=5",
            data=file_bytes
        )

        if walrus_response.status_code == 200:
            walrus_data = walrus_response.json()
            
            if 'newlyCreated' in walrus_data:
                blob_id = walrus_data['newlyCreated']['blobObject']['blobId']
            elif 'alreadyCertified' in walrus_data:
                blob_id = walrus_data['alreadyCertified']['blobId']
            else:
                return Response({"error": "Unexpected Walrus response format."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            walrus_view_url = f"{WALRUS_AGGREGATOR_URL}/v1/blobs/{blob_id}"

            # CONFIGURATION: Replace this with your actual deployed contract package ID
            PACKAGE_ID = "0xc928ce028c0cec567abe9fca873a0a3df362ca9bf3fb8f69c8db6f30b9398d5f" 
            MODULE_NAME = "game"
            
            sui_cmd = ["sui", "client", "call", "--package", PACKAGE_ID, "--module", MODULE_NAME, "--gas-budget", "20000000", "--json"]

            # 2. Match arguments directly to your game.move signatures
            if asset_type == 'character':
                # Save to local database
                nft_record = CharacterNFT.objects.create(name=asset_name, description=description, image_url=walrus_view_url)
                
                # Match parameters: mint_character(name, base_blob_id, walrus_url, ctx)
                sui_cmd.extend([
                    "--function", "mint_character",
                    "--args", asset_name, blob_id, walrus_view_url
                ])
            else:
                # Save to local database
                nft_record = EquippableNFT.objects.create(name=asset_name, description=description, image_url=walrus_view_url)
                
                # Match parameters: mint_accessory(name, category, accessory_blob_id, ctx)
                # Using a default category "hat" for now; can be customized later!
                sui_cmd.extend([
                    "--function", "mint_accessory",
                    "--args", asset_name, "hat", blob_id
                ])

            # 3. Fire the execution to the Sui Testnet via your local active CLI profile
            try:
                result = subprocess.run(sui_cmd, capture_output=True, text=True, check=True)
                sui_tx_output = result.stdout
            except subprocess.CalledProcessError as e:
                return Response({
                    "error": "Sui Testnet minting failed via local CLI execution.",
                    "details": e.stderr
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            return Response({
                "message": f"Successfully uploaded to Walrus, saved locally, and minted on Sui Testnet!",
                "database_id": nft_record.id,
                "blob_id": blob_id,
                "view_url": walrus_view_url,
                "sui_tx_data": sui_tx_output
            }, status=status.HTTP_201_CREATED)

        else:
            return Response({"error": f"Walrus upload failed with status {walrus_response.status_code}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    except Exception as e:
        return Response({"error": f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# =====================================================================
# NEW ADDITIONS: Placeholders for your Sui asset synchronization routes
# =====================================================================

@csrf_exempt
@api_view(['POST'])
def sync_equip_accessory(request):
    """
    Handles syncing an accessory being equipped to a character NFT on Sui.
    """
    return Response({"message": "Sync equip accessory placeholder active."}, status=status.HTTP_200_OK)


@csrf_exempt
@api_view(['POST'])
def sync_remove_accessory(request):
    """
    Handles syncing an accessory being removed from a character NFT on Sui.
    """
    return Response({"message": "Sync remove accessory placeholder active."}, status=status.HTTP_200_OK)


@csrf_exempt
@api_view(['GET'])
def get_rendered_character(request, character_id):
    """
    Retrieves the main character NFT and composites its equipped item images together.
    """
    return Response({
        "message": f"Get rendered character placeholder active for ID: {character_id}."
    }, status=status.HTTP_200_OK)


@csrf_exempt
@api_view(['GET', 'POST'])
def sync_equip_accessory(request):
    if request.method == 'GET':
        return render(request, 'nft_api/equip.html')

    # Extract the on-chain object IDs from the form submission
    character_id = request.data.get('character_id')
    accessory_id = request.data.get('accessory_id')

    if not character_id or not accessory_id:
        return Response({"error": "Missing Character ID or Accessory ID"}, status=status.HTTP_400_BAD_REQUEST)

    # CONFIGURATION: Paste your fresh contract package ID here!
    PACKAGE_ID = "0xc928ce028c0cec567abe9fca873a0a3df362ca9bf3fb8f69c8db6f30b9398d5f" 
    MODULE_NAME = "game"

    # Match your game.move signature: equip_accessory(character, old_item, ctx)
    sui_cmd = [
        r"C:\Users\DELL-PC\Desktop\Sui Overflow project\sui.exe", 
        "client", "call", 
        "--package", PACKAGE_ID, 
        "--module", MODULE_NAME, 
        "--function", "equip_accessory",
        "--args", character_id, accessory_id,
        "--gas-budget", "20000000", 
        "--skip-dependency-verification",
        "--json"
    ]

    try:
        result = subprocess.run(sui_cmd, capture_output=True, text=True, check=True)
        return Response({
            "message": "Accessory successfully swallowed into character on-chain!",
            "sui_tx_data": result.stdout
        }, status=status.HTTP_200_OK)
    except subprocess.CalledProcessError as e:
        return Response({
            "error": "On-chain equipping action failed.",
            "details": e.stderr
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



@api_view(['GET'])
def get_rendered_character(request, character_id):
    """
    Dynamically looks up a character on the Sui Testnet, inspects its swallowed 
    dynamic fields for accessories, layers the graphics using Pillow, and returns the final image.
    """
    # 1. Query the Sui Testnet to read the current state of this specific character object
    sui_cmd = [
        r"C:\Users\DELL-PC\Desktop\Sui Overflow project\sui.exe", "client", "object",
        character_id, "--json"
    ]
    
    try:
        result = subprocess.run(sui_cmd, capture_output=True, text=True, check=True)
        object_data = json.loads(result.stdout)
        
        # FIXED: Defensive check for multiple JSON layouts common in Sui CLI versions
        content = object_data.get('content', {})
        if 'fields' in content:
            fields = content['fields']
        else:
            fields = object_data.get('fields', {})
            
        base_image_url = fields.get('image_url') 
        
    except Exception as e:
        return HttpResponse(f"Error fetching character data from Sui Testnet: {str(e)}", status=500)

    if not base_image_url:
        return HttpResponse("Character base image URL not found on-chain.", status=404)

    # 2. Download the base character graphic from Walrus
    try:
        base_response = requests.get(base_image_url, timeout=10)
        character_img = Image.open(io.BytesIO(base_response.content)).convert("RGBA")
    except Exception as e:
        return HttpResponse(f"Failed to fetch base image from Walrus: {str(e)}", status=500)

    # 3. Check for Swallowed Accessories via Sui Dynamic Object Fields
    sui_df_cmd = [
        r"C:\Users\DELL-PC\Desktop\Sui Overflow project\sui.exe", "client", "dynamic-field",
        character_id, "--json"
    ]
    
    try:
        df_result = subprocess.run(sui_df_cmd, capture_output=True, text=True, check=True)
        df_data = json.loads(df_result.stdout)
        
        # FIXED: Handle dynamic field array wrapping variations safely
        raw_fields = df_data.get('data', []) if isinstance(df_data, dict) else df_data
        
        if raw_fields:
            for field in raw_fields:
                # FIXED: Sui CLI maps the dynamic object's own identifier to 'objectId' or 'name.value'
                accessory_object_id = field.get('objectId') or field.get('name', {}).get('value')
                
                if not accessory_object_id:
                    continue
                
                # Query the accessory details to get its specific Walrus image_url
                acc_cmd = [r"C:\Users\DELL-PC\Desktop\Sui Overflow project\sui.exe", "client", "object", accessory_object_id, "--json"]
                acc_res = subprocess.run(acc_cmd, capture_output=True, text=True, check=True)
                acc_data = json.loads(acc_res.stdout)
                
                acc_content = acc_data.get('content', {})
                if 'fields' in acc_content:
                    acc_fields = acc_content['fields']
                else:
                    acc_fields = acc_data.get('fields', {})
                    
                accessory_url = acc_fields.get('image_url')
                
                if accessory_url:
                    # Download the accessory overlay image (must be a transparent PNG)
                    acc_response = requests.get(accessory_url, timeout=10)
                    accessory_img = Image.open(io.BytesIO(acc_response.content)).convert("RGBA")
                    
                    # Force match accessory dimensions to character dimensions for pixel-perfect overlays
                    accessory_img = accessory_img.resize(character_img.size)
                    
                    # Alpha composite combines the two transparent images smoothly
                    character_img = Image.alpha_composite(character_img, accessory_img)
                    
    except Exception:
        # If dynamic fields are empty or parsing falls through, fall back to clean base character
        pass

    # 4. Serve the combined composite graphic straight back to the browser window
    response_stream = io.BytesIO()
    character_img.save(response_stream, format="PNG")
    
    return HttpResponse(response_stream.getvalue(), content_type="image/png")
