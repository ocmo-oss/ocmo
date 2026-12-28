from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Literal, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.config_schema_extended_tags import ConfigSchemaExtendedTags
    from ..models.propagation_result_schema import PropagationResultSchema
    from ..models.version_schema import VersionSchema


T = TypeVar("T", bound="ConfigSchemaExtended")


@_attrs_define
class ConfigSchemaExtended:
    """
    Attributes:
        name (str): Leaf segment name
        path (str): Full path within the namespace
        node_type (Literal['config']):
        author (str): Last author identifier
        description (str): Markdown description
        tags (ConfigSchemaExtendedTags):
        version_data (VersionSchema):
        propagation (None | PropagationResultSchema | Unset):
    """

    name: str
    path: str
    node_type: Literal["config"]
    author: str
    description: str
    tags: ConfigSchemaExtendedTags
    version_data: VersionSchema
    propagation: None | PropagationResultSchema | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.propagation_result_schema import PropagationResultSchema  # noqa: PLC0415

        name = self.name

        path = self.path

        node_type = self.node_type

        author = self.author

        description = self.description

        tags = self.tags.to_dict()

        version_data = self.version_data.to_dict()

        propagation: dict[str, Any] | None | Unset
        if isinstance(self.propagation, Unset):
            propagation = UNSET
        elif isinstance(self.propagation, PropagationResultSchema):
            propagation = self.propagation.to_dict()
        else:
            propagation = self.propagation

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
                "path": path,
                "node_type": node_type,
                "author": author,
                "description": description,
                "tags": tags,
                "version_data": version_data,
            }
        )
        if propagation is not UNSET:
            field_dict["propagation"] = propagation

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.config_schema_extended_tags import ConfigSchemaExtendedTags  # noqa: PLC0415
        from ..models.propagation_result_schema import PropagationResultSchema  # noqa: PLC0415
        from ..models.version_schema import VersionSchema  # noqa: PLC0415

        d = dict(src_dict)
        name = d.pop("name")

        path = d.pop("path")

        node_type = cast(Literal["config"], d.pop("node_type"))
        if node_type != "config":
            raise ValueError(f"node_type must match const 'config', got '{node_type}'")

        author = d.pop("author")

        description = d.pop("description")

        tags = ConfigSchemaExtendedTags.from_dict(d.pop("tags"))

        version_data = VersionSchema.from_dict(d.pop("version_data"))

        def _parse_propagation(data: object) -> None | PropagationResultSchema | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                propagation_type_0 = PropagationResultSchema.from_dict(data)

                return propagation_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PropagationResultSchema | Unset, data)

        propagation = _parse_propagation(d.pop("propagation", UNSET))

        config_schema_extended = cls(
            name=name,
            path=path,
            node_type=node_type,
            author=author,
            description=description,
            tags=tags,
            version_data=version_data,
            propagation=propagation,
        )

        config_schema_extended.additional_properties = d
        return config_schema_extended

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
