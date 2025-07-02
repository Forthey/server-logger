import { AxiosResponse } from "axios";

import main from "../axios_base/main";
import { Server, PostDirectory, Directory, File, TrackingData } from "../models/response/MainResponse";


export default class MainService {
    static Server = class {
        static async server(offset: number, limit: number): Promise<AxiosResponse<Server[]>> {
            return main.get("/servers", { params: { offset: offset, limit: limit } });
        }

        static async server_by_id(server_id: number): Promise<AxiosResponse<Server>> {
            return main.get(`/server/${server_id}`);
        }
    };

    static Directory = class {
        static async get_directory(server_id: number, offset: number, limit: number): Promise<AxiosResponse<Directory[]>> {
            return main.get("/dirs", { params: { server_id: server_id, offset: offset, limit: limit } });
        }

        static async post_directory(data: PostDirectory): Promise<AxiosResponse<Directory>> {
            return main.post("/dir", data);
        }

        static async get_directory_events(directory_id: number, offset: number, limit: number): Promise<AxiosResponse<File[]>> {
            return main.get(`/dir/${directory_id}/events`, { params: { offset: offset, limit: limit } });
        }

        static async track_directory(data: TrackingData) {
            return main.post("/dir/track", { ...data });
        }

        static async get_tracking_directories(server_id: number, offset: number, limit: number): Promise<AxiosResponse<TrackingData[]>> {
            return main.get("/dir/track", { params: { server_id: server_id, offset: offset, limit: limit } });
        }
    };
};
