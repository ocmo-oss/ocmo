from django.db import models

from .tree import TreeItem


class Folder(TreeItem):
    """
    Folder model - hierarchical resource for grouping other resources.

    Stores generic information only.
    """

    treeitem_ptr = models.OneToOneField(TreeItem, on_delete=models.DB_CASCADE, parent_link=True, primary_key=True)

    def __str__(self):
        return f"{self.namespace.name}:: Folder:: {self.path}"
