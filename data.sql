-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: ecommer
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admindata`
--

DROP TABLE IF EXISTS `admindata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admindata` (
  `adminid` int unsigned NOT NULL AUTO_INCREMENT,
  `admin_username` varchar(50) NOT NULL,
  `admin_email` varchar(50) NOT NULL,
  `admin_address` text,
  `admin_password` varbinary(255) DEFAULT NULL,
  `admin_agree` enum('on','off') DEFAULT NULL,
  `profile_pic` varchar(20) DEFAULT NULL,
  `admin_phone` char(20) DEFAULT NULL,
  PRIMARY KEY (`adminid`),
  UNIQUE KEY `admin_email` (`admin_email`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admindata`
--

LOCK TABLES `admindata` WRITE;
/*!40000 ALTER TABLE `admindata` DISABLE KEYS */;
INSERT INTO `admindata` VALUES (2,'Amulya','amulyaneelam50@gmail.com','Gannavaram',_binary '$2b$12$xsb4nhRat8kHTZKWohKOO.GKq53bCXnihIkKVibbKVc0StP46XMqi','on','Rr5.jpg','1234567890');
/*!40000 ALTER TABLE `admindata` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `items`
--

DROP TABLE IF EXISTS `items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `items` (
  `item_id` binary(16) NOT NULL,
  `item_name` varchar(225) NOT NULL,
  `item_description` text NOT NULL,
  `price` bigint DEFAULT NULL,
  `quantity` varchar(50) DEFAULT NULL,
  `item_category` enum('home_appliances','electronics','fashion','grocery','sports','toys','beauty','others') DEFAULT NULL,
  `item_img` varchar(255) DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `added_by` int unsigned DEFAULT NULL,
  PRIMARY KEY (`item_id`),
  UNIQUE KEY `item_img_name` (`item_img`),
  KEY `added_by` (`added_by`),
  CONSTRAINT `items_ibfk_1` FOREIGN KEY (`added_by`) REFERENCES `admindata` (`adminid`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `items`
--

LOCK TABLES `items` WRITE;
/*!40000 ALTER TABLE `items` DISABLE KEYS */;
INSERT INTO `items` VALUES (_binary '$ˇö¿ã\ï\»\»\‚eHPª','ASUS VivoBook Flip 14','Touch Panel Intel Core i5 11th Gen 1135G7 - (8 GB/512 GB SSD/Windows 10 Home/4 GB Graphics) TP470EZ-EC033TS 2 in 1 Laptop  (14 inch, Transparent Silver, 1.50 kg, With MS Office)',79800,'14','electronics','Ji2.webp','2025-11-13 17:50:28',2),(_binary 'DF\›6¿ä\ï\»\»\‚eHPª','afg','fgcfh',34,'45','grocery','Ra4.jpg','2025-11-13 17:44:13',2),(_binary 'XI\Òô∫\›\õ\Ó\»\‚eHPª','sdfghj','zdxfcv',876,'56','home_appliances','Ma0.desktop-wallpaper-cute-cartoon-girl-sitting-alone-specks.jpg','2025-11-06 12:23:48',2),(_binary 'ÇíÅ!¿é\ï\»\»\‚eHPª','Badminton Racket','FEROC 2 Pieces Aluminium Badminton Racket with 3 Pieces Feather Shuttles with Full-Cover Set,Aluminum, Multicolor (Multicolor)\r\n',800,'3243','sports','Ma6.webp','2025-11-13 18:14:35',2),(_binary 'ã5≤˚¿ã\ï\»\»\‚eHPª',' Saree  ','vallavi fashion \r\nEmbroidered Bollywood Net Saree  (Pink)',500,'232','fashion','Pj6.webp','2025-11-13 17:53:21',2),(_binary '¶v:¿é\ï\»\»\‚eHPª',' Bharat Bullet Train','üöÖ Mirana Vande Bharat Bullet Train - Experience high-speed fun with the Mirana Vande Bharat Bullet Train (High Speed) designed for young explorers. With a realistic engine and sleek design, it delivers excitement, movement, and a mini railway adventure kids will love. A must-have toy train for children who enjoy playing with cars, trucks, and remote control toy',1000,'654','home_appliances','Eq7.webp','2025-11-13 18:15:35',2),(_binary 'ø∏˙*¿ä\ï\»\»\‚eHPª','LED Projector','Step into the world of cinematic brilliance with the Egate i9 Pro projector ‚Äì a compact powerhouse that redefines your audio-visual experience. With its powerful ANSI lumens, wireless connectivity, built-in HiFi stereo speaker, portability, vertical keystone correction, and bi-directional Bluetooth feature, it stands as a testament to innovation and user-centric design. Whether you\'re at home, in the office, or on the move, the Egate i9 Pro redefines the way you experience visual and auditory delight, making every moment a cinematic masterpiece.',4990,'12','electronics','Xg2.webp','2025-11-13 17:47:40',2),(_binary '\À^\ı¿ã\ï\»\»\‚eHPª','Women Fit ','Honky Tonky \r\nWomen Fit and Flare Black, Brown Midi/Calf Length Dress',600,'313','fashion','Bq1.webp','2025-11-13 17:55:08',2),(_binary 'ˇ}Lª\r\á=\»\‚eHPª','Ammu','Pic',31,'1','toys','Lc5.elie-khoury-GidYc-pS9sM-unsplash.jpg','2025-11-06 18:12:04',2);
/*!40000 ALTER TABLE `items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `orders_id` int NOT NULL,
  `itemid` binary(16) DEFAULT NULL,
  `item_name` longtext NOT NULL,
  `item_price` decimal(20,4) NOT NULL,
  `quantity` int unsigned NOT NULL,
  `subtotal` decimal(10,2) NOT NULL,
  `category` enum('home_appliances','electronics','fashion','grocery','sports','toys','beauty','others') DEFAULT NULL,
  `img_name` varchar(15) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `orders_id` (`orders_id`),
  KEY `itemid` (`itemid`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`orders_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`itemid`) REFERENCES `items` (`item_id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,4,_binary 'ø∏˙*¿ä\ï\»\»\‚eHPª','LED Projector',4990.0000,1,4990.00,'electronics',NULL),(2,5,_binary 'ÇíÅ!¿é\ï\»\»\‚eHPª','Badminton Racket',800.0000,2,1600.00,'sports',NULL);
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` varchar(100) NOT NULL,
  `payment_id` varchar(100) NOT NULL,
  `user` varchar(6) DEFAULT NULL,
  `total_amount` decimal(10,2) DEFAULT NULL,
  `delivery` decimal(10,2) DEFAULT NULL,
  `tax` decimal(10,2) DEFAULT NULL,
  `grand_total` decimal(10,2) DEFAULT NULL,
  `status` varchar(50) DEFAULT 'paid',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `user` (`user`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`user`) REFERENCES `userdata` (`userid`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,'order_RjbM5YXSIGSI5Z','pay_RjbMqfI67f1z0R','Qu0',1676.00,40.00,83.80,1799.80,'paid','2025-11-24 19:27:00'),(2,'order_Rjys8Jo17NMKbJ','pay_Rjysa7XYIwtOp9','Qu0',4990.00,40.00,249.50,5279.50,'paid','2025-11-25 18:27:33'),(3,'order_RjyvTnCMvhyb7X','pay_RjyvoEPz5D8QCZ','Qu0',4990.00,40.00,249.50,5279.50,'paid','2025-11-25 18:30:34'),(4,'order_Rjyz4ILZdD1ncq','pay_RjyzLcU0lZoXtn','Qu0',4990.00,40.00,249.50,5279.50,'paid','2025-11-25 18:33:56'),(5,'order_RjzDpHlX6pUJE4','pay_RjzDyHeUomkD3c','Qu0',1600.00,40.00,80.00,1720.00,'paid','2025-11-25 18:47:46');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `review`
--

DROP TABLE IF EXISTS `review`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `review` (
  `review_id` int unsigned NOT NULL AUTO_INCREMENT,
  `rating` enum('1','2','3','4','5') DEFAULT NULL,
  `review_text` longtext,
  `itemid` binary(16) DEFAULT NULL,
  `added_by` varchar(6) DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`review_id`),
  KEY `itemid` (`itemid`),
  KEY `added_by` (`added_by`),
  CONSTRAINT `review_ibfk_1` FOREIGN KEY (`itemid`) REFERENCES `items` (`item_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `review_ibfk_2` FOREIGN KEY (`added_by`) REFERENCES `userdata` (`userid`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `review`
--

LOCK TABLES `review` WRITE;
/*!40000 ALTER TABLE `review` DISABLE KEYS */;
/*!40000 ALTER TABLE `review` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `userdata`
--

DROP TABLE IF EXISTS `userdata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `userdata` (
  `userid` varchar(6) NOT NULL,
  `username` varchar(50) NOT NULL,
  `useremail` varchar(50) NOT NULL,
  `user_phno` varchar(50) NOT NULL,
  `usergender` enum('male','female','other') DEFAULT NULL,
  `useraddress` text NOT NULL,
  `userpassword` varbinary(255) NOT NULL,
  PRIMARY KEY (`userid`),
  UNIQUE KEY `useremail` (`useremail`),
  UNIQUE KEY `user_phno` (`user_phno`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `userdata`
--

LOCK TABLES `userdata` WRITE;
/*!40000 ALTER TABLE `userdata` DISABLE KEYS */;
INSERT INTO `userdata` VALUES ('Kg4','Amulya N','amulyaneelam50@gmail.com','','female','',_binary '$2b$12$DRfsz1uI8qrLeRdliO0v9.8B1VPcCrON7O3jfVgfw5xGL.64wiNiq'),('Qu0','Amulya','amulyan83@gmail.com','1234567890','female','Gannavaram',_binary '$2b$12$SZLL5CCZlIE.K6gKOCarrORDuGXqhJtDAI1Y3Z6K.fSHRsTV6tXti');
/*!40000 ALTER TABLE `userdata` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-11-29 18:23:45
