x = 10:10:200;
my = [69.15, 75.04, 79.15, 80.69, 81.92, 83.17, 83.93, 84.26, 84.56, 85.13, 85.29, 85.58, 85.80, 86.05, 86.50, 86.61, 86.73, 86.90, 86.94, 86.94];
my=my/100;
krum = [65.61, 74.60, 78.19, 79.51, 80.42, 81.77, 82.65, 83.32, 83.66, 84.03, 84.23, 84.62, 84.87, 84.99, 85.11, 85.34, 85.47, 85.61, 85.82, 85.80];
krum = krum /100;

user = [67.27, 75.29, 78.92, 80.68, 81.50, 82.27, 83.12, 83.58, 84.02, 84.43, 84.53, 84.94, 85.29, 85.57, 85.64, 85.65, 85.76, 86.01, 86.16, 86.15];
user = user/100;

avg = [63.14, 72.68, 77.10, 79.04, 79.83, 80.98, 81.94, 82.46, 83.06, 83.60, 83.91, 84.20, 84.52, 84.73, 84.89, 85.02, 85.16, 85.33, 85.68, 85.47];
avg = avg/100;

dp = [28.26, 34.92, 48.30, 53.81, 57.58, 66.60, 61.18, 67.53, 65.51, 71.36, 72.02, 68.95, 72.92, 73.00, 74.22, 73.64, 75.97, 71.84, 75.40, 76.50];
dp = dp/100;

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;
77   77   77;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg
dpc = colors(5, :); % dp-brem

% mc = [62, 107, 7] / 255;
% kc = [237, 177, 32] / 255;
% uc = [126, 47, 142] / 255;
% ac = [217, 83, 25] / 255;

% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'FedAegis');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');
plot(x, dp, '-', 'Marker', 'd', 'Color', dpc, 'LineWidth', 1.5, 'DisplayName', 'DP-BREM');

legend('Location', 'Best', 'FontWeight', 'bold');

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([10, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.2, 0.885]); % Set the Y-axis limits.
yticks(0.2:0.1:0.8); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/mnist_base_test_accuracy.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
