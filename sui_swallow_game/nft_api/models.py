from django.db import models

class CharacterNFT(models.Model):
    """Caches the player's main Character NFT object from the Sui network"""
    sui_object_id = models.CharField(max_length=66, unique=True)
    owner_wallet = models.CharField(max_length=66, db_index=True)
    name = models.CharField(max_length=100)
    level = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (Lvl {self.level})"


class EquippableNFT(models.Model):
    """Tracks individual equippable item NFTs and their parenting state"""
    sui_object_id = models.CharField(max_length=66, unique=True)
    owner_wallet = models.CharField(max_length=66, db_index=True)
    item_type = models.CharField(max_length=50) # e.g., 'weapon', 'shield'
    stat_boost = models.IntegerField(default=0)
    
    # If an item is equipped, this points to the Character holding it. 
    equipped_to = models.ForeignKey(
        CharacterNFT, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name="equipped_items"
    )
    slot_name = models.CharField(max_length=50, null=True, blank=True) # e.g., 'weapon_hand'

    def __str__(self):
        return f"{self.item_type} ({self.sui_object_id[:8]}...)"
