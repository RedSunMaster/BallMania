"""Scenery props that balls bump into but the camera should pass through.

The ball camera's spring arm probes the Camera channel, so a tree or boulder
between the ball and the camera snaps the camera in close. Props matched here
keep blocking balls but ignore the camera. Floors, cliffs and walls still
block it, so the camera never ends up inside the ground or a wall.

Used by the course generators (spawn_sm) and run once over every map:

    import importlib, scenery_camera; importlib.reload(scenery_camera)
    scenery_camera.fix_open_level()        # report and fix the open map
"""
import re

import unreal

# Mesh names (case-insensitive) of props the camera should see through.
SCENERY = re.compile(
    r"tree|palm|pine|birch|boulder|rock|balloon|barrel|crate|mast|lamp|lantern|"
    r"post|pole|sign|bush|flower|mushroom|candle|lollipop|candycane|stump",
    re.IGNORECASE,
)


def is_scenery(mesh):
    return bool(mesh) and bool(SCENERY.search(mesh.get_name()))


def let_camera_through(component):
    """Keep the component's collision but ignore the Camera channel."""
    component.set_collision_response_to_channel(
        unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_IGNORE
    )


def fix_open_level(dry_run=False):
    """Make every blocking scenery prop in the open map ignore the camera.

    Returns a list of (mesh name, count changed). Save the map afterwards.
    """
    changed = {}
    for actor in unreal.EditorLevelLibrary.get_all_level_actors():
        for comp in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh = comp.get_editor_property("static_mesh")
            if not is_scenery(mesh):
                continue
            if comp.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION:
                continue
            if comp.get_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA) == unreal.CollisionResponseType.ECR_IGNORE:
                continue
            if not dry_run:
                actor.modify()
                comp.modify()
                let_camera_through(comp)
            changed[mesh.get_name()] = changed.get(mesh.get_name(), 0) + 1
    return sorted(changed.items())
