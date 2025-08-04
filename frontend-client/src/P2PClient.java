import java.io.*;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import com.google.gson.JsonObject;
import java.util.Arrays;

/*
1. All client-server messages should be utf-8 encoded
2. The server will send the message "Connected to <Server Address>:<Server Port>. Send 'close' to disconnect.\n" to the client when they first connect
3. The server will respond to every client message it receives with a message in the form "Received message '<message>'\n<Output generated from input message>"
4. When the client connects to the server, the first thing it should do is send a message to the server containing the address of its file transfer socket in the format "<address>:<port>"
5. To make a file available to download, send the message "addfile:<filename>" and it'll be added to the dictionary
6. To remove a file from the dictionary, send the message "removefile:<filename>"
7. To get a list of the available files, send the message "availablefiles" and the server will return the dictionary of available files in the form {'<Socket Address>:<Socket Port>': ['<filename>', ...], ...}
8. Send the message "close" to close the client socket and remove it from the dictionary of available files
 */
public class P2PClient {
    private final String serverAddress = "127.0.0.1";
    private final int serverPort = 8080;

    private final int listenPort;
    private final String fileTransferAddress; // Example address/port for file transfer socket

    private final ArrayList<String> files;

    P2PClient(int port) {
        this.listenPort = port;
        fileTransferAddress = "127.0.0.1%d".formatted(port);
        files = new ArrayList<>();
        System.out.printf("Listening for file requests on port %d%n", listenPort);
        new Thread(this::listenForRequests).start();
    }

    private void listenForRequests() {
        try (ServerSocket serverSocket = new ServerSocket(listenPort)) {
//            System.out.printf("Listening for file requests on port %d%n", listenPort);

            while (true) {  // Keep listening indefinitely
                Socket clientSocket = serverSocket.accept();
                System.out.printf("Connected to peer: %s%n", clientSocket.getInetAddress());

                BufferedReader in = new BufferedReader(new InputStreamReader(clientSocket.getInputStream(), StandardCharsets.UTF_8));
                String welcomeMessage = in.readLine();
                System.out.printf("Received from connection: %s%n", welcomeMessage);

                String[] split = welcomeMessage.split(":");
                sendFile(clientSocket, split[1]);
            }

        } catch (IOException e) {
            throw new RuntimeException(e);
        }
    }

    private void sendFile(Socket clientSocket, String filename) {
        try (BufferedInputStream bis = new BufferedInputStream(new FileInputStream(filename));
             OutputStream os = clientSocket.getOutputStream()) {

            byte[] buffer = new byte[4096];
            int bytesRead;

            while ((bytesRead = bis.read(buffer)) != -1) {
                os.write(buffer, 0, bytesRead);
            }

            System.out.println("File sent successfully.");
        } catch (IOException e) {
            throw new RuntimeException(e);
        } finally {
            try {
                clientSocket.close();
            } catch (IOException e) {
                throw new RuntimeException(e);
            }
        }
    }

    public void requestFile(String peerAddress, int peerPort, String filename, String outputFilePath) {
       try (Socket socket = new Socket(peerAddress, peerPort);
            PrintWriter out = new PrintWriter(socket.getOutputStream(), true);
            InputStream in = socket.getInputStream();
            BufferedOutputStream bos = new BufferedOutputStream(new FileOutputStream(outputFilePath))) {

           out.println("request:" + filename);

           byte[] buffer = new byte[4096];
           int bytesRead;

           while ((bytesRead = in.read(buffer)) != -1) {
               bos.write(buffer, 0, bytesRead);
           }

       } catch (IOException e) {
           throw new RuntimeException(e);
       }
    }

    public boolean addFile(String filename) {
        try (Socket socket = new Socket(serverAddress, serverPort);
             BufferedWriter out = new BufferedWriter(new OutputStreamWriter(socket.getOutputStream(), StandardCharsets.UTF_8));
             BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream(), StandardCharsets.UTF_8))) {

//            if(!confirmServerConnection(out, in)) {
//                return false;
//            }
            JsonObject json = new JsonObject();
            json.addProperty("message", "addfile");
            json.addProperty("id", 1);
            json.addProperty("filename", filename);
            json.addProperty("filesize", 100);

            // Send JSON string
            out.write(json.toString());
            out.flush();

            // 5. Read response to addfile
//            String addFileResponse = in.readLine();
//            files.add(filename);
            return true;
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }

    public void removeFile(String filename) {
        try (Socket socket = new Socket(serverAddress, serverPort);
             PrintWriter out = new PrintWriter(socket.getOutputStream(), true, StandardCharsets.UTF_8);
             BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream(), StandardCharsets.UTF_8))) {

            if(!confirmServerConnection(out, in)) {
                return;
            }

            JsonObject json = new JsonObject();
            json.addProperty("message", "removefile");
            json.addProperty("id", 1);
            json.addProperty("filename", filename);

            // Send JSON string
            out.write(json.toString());
            out.flush();

            // 5. Read response to addfile
            String addFileResponse = in.readLine();
            files.remove(filename);
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }

    public String requestMetadata() {
        try (Socket socket = new Socket(serverAddress, serverPort);
             PrintWriter out = new PrintWriter(socket.getOutputStream(), true, StandardCharsets.UTF_8);
             BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream(), StandardCharsets.UTF_8))) {

            confirmServerConnection(out, in);

            JsonObject json = new JsonObject();
            json.addProperty("message", "metadata");

            // Send JSON string
            out.write(json.toString());
            out.flush();

            // 5. Read response to addfile
            return in.readLine();
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }

    public String fileLocation(String filename) {
        try (Socket socket = new Socket(serverAddress, serverPort);
             PrintWriter out = new PrintWriter(socket.getOutputStream(), true, StandardCharsets.UTF_8);
             BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream(), StandardCharsets.UTF_8))) {

            confirmServerConnection(out, in);

            JsonObject json = new JsonObject();
            json.addProperty("message", "filelocation");
            json.addProperty("filename", filename);

            // Send JSON string
            out.write(json.toString());
            out.flush();

            // 5. Read response to addfile
            return in.readLine();
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }

    public boolean confirmServerConnection(PrintWriter out, BufferedReader in) {
        try {
            out.println(fileTransferAddress);
            in.readLine();
            String ackMessage = in.readLine();
            return ackMessage.equals("ack");
        } catch (IOException e) {
            throw new RuntimeException(e);
        }
    }

//    public void closeServerConnection(PrintWriter out, BufferedReader in) {
//        try {
//            out.println("close");
//            System.out.println("Sent to server: close");
//            String closeResponse = in.readLine();
//            System.out.println("Received from server: " + closeResponse);
//        } catch (IOException e) {
//            throw new RuntimeException(e);
//        }
//    }
}


