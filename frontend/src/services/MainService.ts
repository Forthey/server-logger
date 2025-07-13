import { AxiosResponse } from "axios";

import getAxiosInstance from "../axios_base/axiosFabric";
import { Server, PostDirectory, Directory, Event, TrackingData, TrackingPatchData } from "../models/response/MainResponse";
import ConfigFabric from "../utils/config";


export default class MainService {
    static main = getAxiosInstance((new ConfigFabric()).getConfig().main_service.url);

    static Server = class {
        static async server(offset: number, limit: number): Promise<AxiosResponse<Server[]>> {
            return MainService.main.get("/servers", { params: { offset: offset, limit: limit } });
        }

        static async server_by_id(server_id: number): Promise<AxiosResponse<Server>> {
            return MainService.main.get(`/server/${server_id}`);
        }
    };

    static Directory = class {
        static async get_directory(server_id: number, offset: number, limit: number): Promise<AxiosResponse<Directory[]>> {
            return MainService.main.get("/dirs", { params: { server_id: server_id, offset: offset, limit: limit } });
        }

        static async post_directory(data: PostDirectory): Promise<AxiosResponse<Directory>> {
            return MainService.main.post("/dir", data);
        }

        static async untrack_directory(directory_id: number) {
            return MainService.main.delete(`/dir/${directory_id}/track`)
        }

        static async delete_directory(directory_id: number) {
            return MainService.main.delete(`/dir/${directory_id}`)
        }

        static async get_directory_events(directory_id: number, offset: number, limit: number): Promise<AxiosResponse<Event[]>> {
            return MainService.main.get(`/dir/${directory_id}/events`, { params: { offset: offset, limit: limit } });
        }

        static async track_directory(data: TrackingData) {
            return MainService.main.post("/dir/track", { ...data });
        }

        static async get_tracking_directory(directory_id: number): Promise<AxiosResponse<TrackingData>> {
            return MainService.main.get("/dir/track", { params: { directory_id: directory_id } });
        }

        static async patch_tracking_directory(directory_id: number, data: TrackingPatchData) {
            return MainService.main.patch(`/dir/${directory_id}/track`, { ...data });
        }
    };
};
