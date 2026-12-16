x = 10:10:200;
my = [1.81,1.51,1.30,1.16,1.04,0.96,0.89,0.84,0.79,0.75,0.72,0.69,0.66,0.64,0.62,0.60,0.59,0.58,0.57,0.55];
krum = [1.914, 1.642, 1.448, 1.292, 1.174, 1.084, 1.013, 0.9497, 0.8986, 0.857, 0.8287, 0.7947, 0.7692, 0.7463, 0.7236, 0.7067, 0.692, 0.6769, 0.6621, 0.6473];
user = [1.921, 1.654, 1.461, 1.301, 1.185, 1.1, 1.033, 0.9748, 0.9213, 0.8739, 0.8416, 0.808, 0.7808, 0.7622, 0.7399, 0.7255, 0.7101, 0.6979, 0.6879, 0.6744];
avg = [1.918, 1.643, 1.444, 1.288, 1.173, 1.085, 1.013, 0.9523, 0.9024, 0.8594, 0.8288, 0.7946, 0.7676, 0.7451, 0.7227, 0.7064, 0.6904, 0.6751, 0.6595, 0.6461];

mc = [62, 107, 7] / 255;
kc = [237, 177, 32] / 255;
uc = [126, 47, 142] / 255;
ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'BIT-FL');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'Best', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.5, 1.71]); % Set the axis limits.
yticks(0.6:0.3:1.8); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/80_nonatt_train_mnist.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
