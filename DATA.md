# Eve Online Static Data JSONL Inventory

This document lists the static data sets available under `eve-online-static-data-jsonl`.
Every dataset is stored as JSON Lines (`.jsonl`), where each line is one JSON object.
Most records use an `_key` field as the primary identifier and reference other records by ID.

## UML Overview

The most important relationships are:

- `categories` contain `groups`
- `groups` contain `types`
- `types` reference dogma, materials, bonuses, and market groups
- `mapRegions` contain `mapConstellations`, which contain `mapSolarSystems`
- `npcCorporations` own `npcStations`
- `stationServices` and `stationOperations` describe what NPC stations offer
- `skins` are linked to `skinLicenses` and `skinMaterials`

The Mermaid source files are available in `diagrams/`, and generated output can be created with `make diagrams`.

```mermaid
classDiagram
    class Category {
      +int _key
      +LocaleString name
      +bool published
    }
    class Group {
      +int _key
      +int categoryID
      +LocaleString name
      +bool published
    }
    class Type {
      +int _key
      +int groupID
      +LocaleString name
      +int portionSize
      +bool published
    }
    class TypeDogma {
      +int _key
      +int typeID
      +int attributeID
      +int value
    }
    class MapRegion {
      +int _key
      +LocaleString name
    }
    class MapConstellation {
      +int _key
      +int regionID
      +LocaleString name
    }
    class MapSolarSystem {
      +int _key
      +int constellationID
      +LocaleString name
      +float securityStatus
    }
    class NPCCorporation {
      +int _key
      +LocaleString name
      +int factionID
    }
    class NPCStation {
      +int _key
      +int corporationID
      +LocaleString name
    }
    class Skin {
      +int _key
      +int itemID
      +int licenseID
      +int materialID
    }
    Category <|-- Group
    Group <|-- Type
    Type o-- TypeDogma
    MapRegion <|-- MapConstellation
    MapConstellation <|-- MapSolarSystem
    NPCCorporation <|-- NPCStation
    Skin o-- SkinLicense
    Skin o-- SkinMaterial
```

## Dogma and Manufacturing UML

This diagram shows how item types relate to dogma attributes, bonus definitions, and material requirements.

```mermaid
classDiagram
    class Type {
      +int _key
      +int groupID
      +LocaleString name
      +int portionSize
      +bool published
    }
    class TypeBonus {
      +int _key
      +int typeID
      +int bonusTypeID
      +float value
    }
    class TypeDogma {
      +int _key
      +int typeID
      +int attributeID
      +float value
    }
    class TypeMaterial {
      +int _key
      +int typeID
      +int materialTypeID
      +int quantity
    }
    class DogmaAttribute {
      +int _key
      +LocaleString name
      +int unitID
    }
    class DogmaUnit {
      +int _key
      +LocaleString name
      +LocaleString displayName
    }
    Type o-- TypeBonus
    Type o-- TypeDogma
    Type o-- TypeMaterial
    TypeDogma --> DogmaAttribute
    DogmaAttribute --> DogmaUnit
```

## Table of Contents

- [agentsInSpace](#agentsinspace)
- [agentTypes](#agenttypes)
- [ancestries](#ancestries)
- [archetypes](#archetypes)
- [bloodlines](#bloodlines)
- [blueprints](#blueprints)
- [categories](#categories)
- [certificates](#certificates)
- [characterAttributes](#characterattributes)
- [cloneGrades](#clonegrades)
- [compressibleTypes](#compressibletypes)
- [contrabandTypes](#contrabandtypes)
- [controlTowerResources](#controltowerresources)
- [corporationActivities](#corporationactivities)
- [dbuffCollections](#dbuffcollections)
- [dogmaAttributeCategories](#dogmaattributecategories)
- [dogmaAttributes](#dogmaattributes)
- [dogmaEffects](#dogmaeffects)
- [dogmaUnits](#dogmaunits)
- [dungeons](#dungeons)
- [dynamicItemAttributes](#dynamicitemattributes)
- [factions](#factions)
- [freelanceJobSchemas](#freelancejobschemas)
- [graphics](#graphics)
- [groups](#groups)
- [icons](#icons)
- [landmarks](#landmarks)
- [mapAsteroidBelts](#mapasteroidbelts)
- [mapConstellations](#mapconstellations)
- [mapMoons](#mapmoons)
- [mapPlanets](#mapplanets)
- [mapRegions](#mapregions)
- [mapSecondarySuns](#mapsecondarysuns)
- [mapSolarSystems](#mapsolarsystems)
- [mapStargates](#mapstargates)
- [mapStars](#mapstars)
- [marketGroups](#marketgroups)
- [masteries](#masteries)
- [mercenaryTacticalOperations](#mercenarytacticaloperations)
- [metaGroups](#metagroups)
- [npcCharacters](#npccharacters)
- [npcCorporationDivisions](#npccorporationdivisions)
- [npcCorporations](#npccorporations)
- [npcStations](#npcstations)
- [planetResources](#planetresources)
- [planetSchematics](#planetschematics)
- [races](#races)
- [skinLicenses](#skinlicenses)
- [skinMaterials](#skinmaterials)
- [skins](#skins)
- [sovereigntyUpgrades](#sovereigntyupgrades)
- [stationOperations](#stationoperations)
- [stationServices](#stationservices)
- [translationLanguages](#translationlanguages)
- [typeBonus](#typebonus)
- [typeDogma](#typedogma)
- [typeLists](#typelists)
- [typeMaterials](#typematerials)
- [types](#types)
- [_sde](#_sde)

## agentsInSpace

Records for agents currently found in space, including NPC pilots and their assigned area.
Common fields: `_key`, `agentID`, `shipTypeID`, `locationID`, `solarSystemID`, `factionID`, and `isMobile`.

## agentTypes

Specialized metadata for agents and their roles, often used by AI or mission systems.
Common fields: `_key`, `name`, `factionID`, and role-specific flags.

## ancestries

Player character ancestry definitions used for character creation and background flavor.
Common fields: `_key`, `name`, `bloodlineID`, `description`, and attribute bonuses.

## archetypes

AI and NPC archetypes describing behavior classes or mission types.
Common fields: `_key`, `name`, `description`, and `archetypeGroupID`.

## bloodlines

Player character bloodline records with racial and ancestry affiliation.
Common fields: `_key`, `name`, `raceID`, `shipTypeID`, `description`, and `shipName`.

## blueprints

Blueprint definitions for manufacturing and invention.
Common fields: `_key`, `productTypeID`, `blueprintTypeID`, `maxProductionLimit`, and `materialEfficiency`.

## categories

Top-level item category definitions such as ships, modules, implants, and resources.
Common fields: `_key`, `name`, `published`.

## certificates

Certificate and medal definitions for player achievements or unlocks.
Common fields: `_key`, `name`, `categoryID`, `grade`, `description`, and `requiredCertificates`.

## characterAttributes

Character attribute metadata describing the set of possible stats a character can have.
Common fields: `_key`, `name`, `description`, and attribute category.

## cloneGrades

Definitions for clone grades, which affect clone costs, capacity, and station services.
Common fields: `_key`, `name`, `cost`, and availability flags.

## compressibleTypes

Types of items that can be compressed into stackable containers.
Common fields: `_key`, `typeID`, `maxCompressibleVolume`, and compression flags.

## contrabandTypes

Security classification for contraband items and how they are treated by customs.
Common fields: `_key`, `typeID`, `contrabandTypeID`, and penalty multipliers.

## controlTowerResources

Resources consumed or produced by player-owned structures such as control towers.
Common fields: `_key`, `typeID`, `resourceTypeID`, `quantity`, and `cycleTime`.

## corporationActivities

Activities that NPC and player corporations can undertake.
Common fields: `_key`, `name`, `description`, and activity type.

## dbuffCollections

Developer or system-defined buff collections and grouping metadata.
Common fields: `_key`, `name`, `description`, and contained buff IDs.

## dogmaAttributeCategories

Logical categories for dogma attributes used in the game’s effect system.
Common fields: `_key`, `name`, and display order.

## dogmaAttributes

The full set of game attributes used by modules, ships, implants, and skills.
Common fields: `_key`, `name`, `description`, `unitID`, and display flags.

## dogmaEffects

Effect definitions that drive the game’s dogma engine.
Common fields: `_key`, `name`, `effectCategory`, `preExpression`, `postExpression`, and targeted attribute IDs.

## dogmaUnits

Units used by dogma attributes such as seconds, meters, and percent.
Common fields: `_key`, `name`, `displayName`, and `description`.

## dungeons

Dungeon and encounter area definitions for instanced content.
Common fields: `_key`, `name`, `systemID`, `regionID`, and behavior flags.

## dynamicItemAttributes

Runtime-modified item attribute definitions for items whose properties can change.
Common fields: `_key`, `attributeID`, `typeID`, and dynamic value rules.

## factions

NPC faction definitions representing in-game alliances and political groups.
Common fields: `_key`, `name`, `raceIDs`, and factional relationships.

## freelanceJobSchemas

Schema definitions for freelance job types and their parameters.
Common fields: `_key`, `jobTypeID`, `requirements`, and reward structure.

## graphics

Metadata for graphical assets, including models, icons, and visual layers.
Common fields: `_key`, `graphicID`, `typeID`, `iconID`, and file references.

## groups

Second-level grouping of item types, such as weapon systems, drones, and ore.
Common fields: `_key`, `categoryID`, `name`, `fittableNonSingleton`, and `published`.

## icons

Icon metadata and image references for UI and item display.
Common fields: `_key`, `iconID`, `iconFile`, and state names.

## landmarks

In-space landmark metadata used to highlight specific points of interest.
Common fields: `_key`, `name`, `systemID`, `position`, and type.

## mapAsteroidBelts

Asteroid belt records and their position within solar systems.
Common fields: `_key`, `systemID`, `position`, and asteroid type counts.

## mapConstellations

Constellation records grouping solar systems.
Common fields: `_key`, `regionID`, `name`, `position`, and center coordinates.

## mapMoons

Moon definitions for planets and solar systems.
Common fields: `_key`, `planetID`, `name`, `position`, and radius.

## mapPlanets

Planet records for solar systems, including type and orbit data.
Common fields: `_key`, `systemID`, `name`, `position`, `radius`, and type.

## mapRegions

High-level region definitions such as domain or Forge regions.
Common fields: `_key`, `name`, `description`, `factionID`, and boundaries.

## mapSecondarySuns

Secondary star definitions for systems with more than one star.
Common fields: `_key`, `systemID`, `name`, `position`, and stellar type.

## mapSolarSystems

Solar system records, including security status, position, border flags, and route data.
Common fields: `_key`, `constellationID`, `regionID`, `name`, `securityStatus`, and `starID`.

## mapStargates

Stargate records describing travel links between solar systems.
Common fields: `_key`, `systemID`, `destinationSystemID`, `name`, and faction ID.

## mapStars

Star definitions used by solar systems and star systems.
Common fields: `_key`, `name`, `typeID`, `temperature`, and luminosity.

## marketGroups

Marketplace category groupings for browsing and filtering trade goods.
Common fields: `_key`, `name`, `parentGroupID`, and icon references.

## masteries

Mastery level definitions for ships or ship weapons.
Common fields: `_key`, `name`, `description`, and skill prerequisites.

## mercenaryTacticalOperations

Definitions of mercenary combat operations and mission templates.
Common fields: `_key`, `name`, `type`, `rewards`, and required standings.

## metaGroups

Meta group definitions used to classify special subsets of items and blueprints.
Common fields: `_key`, `name`, `parentGroupID`, and description.

## npcCharacters

NPC character records used for agents, NPC pilots, and story characters.
Common fields: `_key`, `name`, `corporationID`, `factionID`, and portrait references.

## npcCorporationDivisions

Division definitions inside NPC corporations, often linked to station services.
Common fields: `_key`, `corporationID`, `divisionName`, and operation capabilities.

## npcCorporations

NPC corporation definitions, the owners of stations, agents, and services.
Common fields: `_key`, `name`, `factionID`, `allianceID`, and tax rates.

## npcStations

NPC station metadata including location, corporation owner, and services offered.
Common fields: `_key`, `stationID`, `corporationID`, `systemID`, `name`, and security flags.

## planetResources

Resources that can be extracted from planets.
Common fields: `_key`, `planetID`, `typeID`, `quantity`, and rarity.

## planetSchematics

Planetary schematics and blueprint-like definitions for resource extraction.
Common fields: `_key`, `schematicID`, `productTypeID`, `inputTypeIDs`, and yields.

## races

Player race definitions used for character creation and faction alignment.
Common fields: `_key`, `name`, `description`, and ancestry links.

## skinLicenses

License definitions for applying cosmetic ship skins.
Common fields: `_key`, `name`, `typeID`, `regionID`, and availability.

## skinMaterials

Skin material metadata that defines how skins appear on models.
Common fields: `_key`, `licenseTypeID`, `materialTypeID`, and layer values.

## skins

Ship skin metadata that ties together item, license, and material records.
Common fields: `_key`, `skinID`, `typeID`, `licenseTypeID`, and `materialSetID`.

## sovereigntyUpgrades

Definitions for sovereignty structure upgrade modules and their effects.
Common fields: `_key`, `upgradeTypeID`, `name`, and `effectTypeID`.

## stationOperations

Station operation metadata describing what services and functions stations can run.
Common fields: `_key`, `operationID`, `name`, `description`, and station service links.

## stationServices

Descriptions of services offered inside stations, such as repair, market, or industry.
Common fields: `_key`, `serviceID`, `name`, `description`, and station availability.

## translationLanguages

Language definitions used for localized strings in the dataset.
Common fields: `_key`, `languageID`, `name`, and `localeCode`.

## typeBonus

Bonus definitions attached to item types.
Common fields: `_key`, `typeID`, `bonusTypeID`, and bonus value.

## typeDogma

Link table tying item types to dogma attributes.
Common fields: `_key`, `typeID`, `attributeID`, and modifier values.

## typeLists

Lists of item type relationships, such as drops, blueprints, or assembled sets.
Common fields: `_key`, `typeID`, `childTypeID`, `quantity`, and list type.

## typeMaterials

Material requirements for manufacturing or blueprint copying.
Common fields: `_key`, `typeID`, `materialTypeID`, `quantity`, and damage multiplier.

## types

The core item/type definitions for ships, modules, ammo, and more.
Common fields: `_key`, `groupID`, `name`, `mass`, `portionSize`, and `published`.

## _sde

SDE metadata for this export, including build number and release date.
Common fields: `_key`, `buildNumber`, and `releaseDate`.

