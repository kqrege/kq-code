export class SearchState {
    constructor(fetcher) {
        this.fetcher = fetcher;
        this.results = [];
        this.error = null;
        this.busy = false;
    }

    async search(query) {
        this.busy = true;
        try {
            const data = await this.fetcher(query);
            this.results = data;
            this.error = null;
            return data;
        } catch (err) {
            this.error = err;
            throw err;
        } finally {
            this.busy = false;
        }
    }
}
