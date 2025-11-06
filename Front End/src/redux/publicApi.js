import axios from "axios";

const publicAPI = axios.create({
    baseURL:"http://100.26.81.244"
});

export default publicAPI;