import { createBrowserRouter } from "react-router-dom";

import Error from "./components/Error"
import Auth from "./components/Auth/Auth"


const router = createBrowserRouter([{
    path: "/",
    errorElement: <Error/>,
    children: [
        {
            path: "auth",
            element: <Auth/>
        }
    ]
}]);


export default router;