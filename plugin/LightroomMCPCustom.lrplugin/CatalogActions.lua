local ActionUtils = require "ActionUtils"

local CatalogActions = {}

function CatalogActions.getSelectedPhotos(params)
    local catalog = ActionUtils.getCatalog()
    local limit = 200
    if params and params.limit then
        local parsed = tonumber(params.limit)
        if parsed and parsed > 0 then
            limit = math.floor(parsed)
        end
    end

    local result = {}
    local total = 0

    catalog:withReadAccessDo(function()
        local photos = catalog:getTargetPhotos() or {}
        total = #photos
        local count = math.min(total, limit)
        for i = 1, count do
            result[#result + 1] = ActionUtils.photoToSummary(photos[i])
        end
    end)

    return {
        total_selected = total,
        returned = #result,
        photos = result,
    }
end

function CatalogActions.getActivePhoto(_)
    local catalog = ActionUtils.getCatalog()
    local summary = nil

    catalog:withReadAccessDo(function()
        local active = catalog:getTargetPhoto()
        if not active then
            error("No active photo selected")
        end
        summary = ActionUtils.photoToSummary(active)
    end)

    if not summary then
        error("No active photo selected")
    end

    return {
        photo = summary,
    }
end

function CatalogActions.findPhotoByPath(params)
    if not params or type(params.path) ~= "string" or params.path == "" then
        error("path is required")
    end

    local catalog = ActionUtils.getCatalog()
    local photo = nil

    catalog:withReadAccessDo(function()
        photo = catalog:findPhotoByPath(params.path)
    end)

    if not photo then
        return {
            found = false,
            path = params.path,
        }
    end

    return {
        found = true,
        photo = ActionUtils.photoToSummary(photo),
    }
end

function CatalogActions.createVirtualCopy(params)
    local catalog = ActionUtils.getCatalog()
    local photos = ActionUtils.resolvePhotos(params)
    if not photos or #photos == 0 then
        error("No target photos found")
    end

    local created = 0
    local failures = {}

    catalog:withWriteAccessDo("MCP Create Virtual Copies", function()
        for _, photo in ipairs(photos) do
            local ok, err = pcall(function()
                catalog:createVirtualCopies(nil)
            end)
            if ok then
                created = created + 1
            else
                failures[#failures + 1] = {
                    local_id = photo.localIdentifier,
                    error = tostring(err),
                }
            end
        end
    end)

    return {
        requested = #photos,
        created = created,
        failures = failures,
    }
end

function CatalogActions.selectPhotos(params)
    local ids = params and params.local_ids
    if type(ids) ~= "table" or #ids == 0 then
        error("local_ids is required")
    end
    local catalog = ActionUtils.getCatalog()
    local photos = ActionUtils.resolvePhotos(params)
    if #photos ~= #ids then
        error(string.format("resolved %d of %d photos", #photos, #ids))
    end
    -- The photos must be visible in the grid to be selected: show their folder first.
    local folder = nil
    catalog:withReadAccessDo(function()
        local path = photos[1]:getRawMetadata("path")
        folder = catalog:getFolderByPath(path:match("^(.*)/[^/]+$"))
    end)
    if folder then
        catalog:setActiveSources({ folder })
    end
    local others = {}
    for i = 2, #photos do
        others[#others + 1] = photos[i]
    end
    catalog:setSelectedPhotos(photos[1], others)
    return { selected = #photos }
end

return CatalogActions
