import java.util.Random;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Random rand = new Random();
        P2PClient client = new P2PClient(9000 + rand.nextInt(50));

        while (true) {
            Scanner sc = new Scanner(System.in);
            System.out.print("1 - Add File to Server\n" +
                    "2 - Remove File from Server\n" +
                    "3 - Request Metadata\n" +
                    "4 - Request File Location\n" +
                    "5 - Request File from Client\n" +
                    "6 - Exit\n" +
                    "Enter command: ");
            switch (sc.nextInt()) {
                case 1: //add file
                    System.out.print("File to add to server: ");
                    sc.nextLine();
                    client.addFile(sc.nextLine());
                    break;
                case 2: //remove file
                    System.out.print("File to remove from server: ");
                    sc.nextLine();
                    client.removeFile(sc.nextLine());
                    break;
                case 3: //request metadata
                    printMetadata(client.requestMetadata());
                    break;
                case 4:
                    System.out.print("File to locate: ");
                    sc.nextLine();
                    String filename = sc.nextLine();
                    System.out.println(client.fileLocation(filename));
                    break;
                case 5: //request file from client
                    System.out.print("Enter P2P Client Address (IP:PORT): ");
                    sc.nextLine();
                    String address = sc.nextLine();
                    String[] split = address.split(":");
                    System.out.print("File requesting: ");
                    String file = sc.nextLine();
                    client.requestFile(split[0], Integer.parseInt(split[1]), file, "return.txt");
                    break;
                case 6:
                    System.exit(0);
                    break;
                default:
                    break;
            }
        }
    }

    private static void printMetadata(String metadata) {
        String[] split = metadata.split(",");
        for(String s : split) {
            System.out.println(s);
        }
    }
}

