export class ChatWebSocket {
  private ws: WebSocket | null = null;
  private url: string;
  private token: string;
  private onMessage: (data: any) => void;
  private onError: (error: Error) => void;
  private onClose: () => void;

  constructor(
    url: string,
    token: string,
    onMessage: (data: any) => void,
    onError: (error: Error) => void,
    onClose: () => void
  ) {
    this.url = url;
    this.token = token;
    this.onMessage = onMessage;
    this.onError = onError;
    this.onClose = onClose;
  }

  connect(): void {
    try {
      this.ws = new WebSocket(`${this.url}?token=${this.token}`);
      
      this.ws.onopen = () => {
        console.log('WebSocket connected');
      };
      
      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          this.onMessage(data);
        } catch (error) {
          this.onError(error as Error);
        }
      };
      
      this.ws.onerror = (error) => {
        this.onError(new Error('WebSocket error'));
      };
      
      this.ws.onclose = () => {
        this.onClose();
      };
    } catch (error) {
      this.onError(error as Error);
    }
  }

  send(data: any): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    } else {
      this.onError(new Error('WebSocket is not connected'));
    }
  }

  close(): void {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }
}
