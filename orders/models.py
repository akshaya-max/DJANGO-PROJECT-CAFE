from django.db import models
from menu.models import Menu

class Order(models.Model):
    # Allow NULL temporarily to avoid migration prompts
    item = models.ForeignKey(Menu, on_delete=models.CASCADE, null=True, blank=True)
    
    quantity = models.PositiveIntegerField(default=1)
    
    # Allow NULL temporarily for existing rows; auto_now_add still works for new rows
    ordered_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def __str__(self):
        return f"{self.quantity} x {self.item.name if self.item else 'No item'}"
