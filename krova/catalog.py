"""The public catalog: regions with capacity, selectable images and pricing."""

from __future__ import annotations

from ._generated.api.public import get_images as _get_images
from ._generated.api.public import get_pricing as _get_pricing
from ._generated.api.public import get_regions as _get_regions
from ._generated.models.get_images_response_200 import GetImagesResponse200
from ._generated.models.get_pricing_response_200 import GetPricingResponse200
from ._generated.models.get_regions_response_200 import GetRegionsResponse200
from ._generated.models.image import Image
from ._generated.models.region import Region
from ._http import Transport


class Catalog:
    """``client.catalog``: what you can pick when you create a Cube. The API needs no key for it."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def regions(self) -> list[Region]:
        """Regions with capacity. A region's ``slug`` is what ``cubes.create(region=...)`` takes."""
        response = self._transport.call(_get_regions)
        return GetRegionsResponse200.from_dict(response.json()).regions

    def images(self) -> list[Image]:
        """OS images. An image's ``id`` is what ``cubes.create(image=...)`` takes."""
        response = self._transport.call(_get_images)
        return GetImagesResponse200.from_dict(response.json()).images

    def pricing(self) -> GetPricingResponse200:
        """The hourly rates and vCPU volume tiers (which price only ``legacy`` Cubes, in Spaces
        that already billed by the hour), the paid plans, the Sandbox Pool prices and bounds
        (``pool``) and the five monthly Cube sizes with their prices (``cube_sizes``). A server
        that has not launched the pools sends ``pool`` as ``None`` and ``cube_sizes`` empty."""
        response = self._transport.call(_get_pricing)
        return GetPricingResponse200.from_dict(response.json())
