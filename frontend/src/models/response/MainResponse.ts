export interface Server {
    id:         number
    ip_address: string
    is_active:  true
    created_at: Date
}


export interface PostDirectory {
    path:       string
    server_id:  number
}


interface IdBase {
    id: number
}


export interface Directory extends IdBase, PostDirectory {
    created_at: Date
}


interface DirectoryBase {
    directory_id:   number
}


export interface File extends IdBase, DirectoryBase {
    filename:       string
    line_number:    number
    created_at:     string
}


export interface TrackingPatchData {
    keywords: string[]
    file_extensions: string[]
}


export interface TrackingData extends DirectoryBase, TrackingPatchData {
}

